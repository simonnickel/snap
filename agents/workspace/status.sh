#!/usr/bin/env bash
set -uo pipefail

# Reports the git status of every repository in the workspace and problems with the agent setup.
# Usage: status.sh [--hook]
#   --hook  Print the report as Claude Code SessionStart hook JSON.

AS_HOOK=false
case "${1:-}" in
    "") ;;
    --hook) AS_HOOK=true ;;
    *) echo "Usage: $(basename "$0") [--hook]" >&2; exit 2 ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="$(cd "$SCRIPT_DIR/../../.." && pwd)"

# Bounds the fetch, so an unreachable remote does not hold up the session start.
FETCH_TIMEOUT_SECONDS=10

repos=()
for dir in "$WORKSPACE_DIR"/*/; do
    [[ -d "$dir/.git" ]] && repos+=("${dir%/}")
done

# Fetch all repositories in parallel. A failed fetch is reported per repository.
fetch_failed_dir="$(mktemp -d)"
for repo in "${repos[@]}"; do
    (
        GIT_TERMINAL_PROMPT=0 git -C "$repo" fetch --quiet --prune > /dev/null 2>&1 &
        pid=$!
        # Detached from the output and stopped together with its sleep, so no process holds the output open.
        (
            sleep "$FETCH_TIMEOUT_SECONDS" &
            sleeper=$!
            trap 'kill "$sleeper" 2>/dev/null; exit' TERM
            wait "$sleeper" && kill "$pid" 2>/dev/null
        ) > /dev/null 2>&1 &
        watchdog=$!
        wait "$pid" || touch "$fetch_failed_dir/$(basename "$repo")"
        kill "$watchdog" 2>/dev/null
    ) 2>/dev/null &
done
wait

report=""
for repo in "${repos[@]}"; do
    name="$(basename "$repo")"
    details=()

    branch="$(git -C "$repo" symbolic-ref --short -q HEAD || echo "detached")"
    upstream="$(git -C "$repo" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)"

    if [[ -z "$upstream" ]]; then
        details+=("no upstream")
    else
        read -r ahead behind < <(git -C "$repo" rev-list --left-right --count HEAD...@{u})
        [[ "$ahead" -gt 0 ]] && details+=("$ahead to push")
        [[ "$behind" -gt 0 ]] && details+=("$behind to pull")
    fi

    staged=0; modified=0; untracked=0; conflicted=0
    while IFS= read -r line; do
        x="${line:0:1}"; y="${line:1:1}"
        if [[ "$x$y" == "??" ]]; then
            untracked=$((untracked + 1))
        elif [[ "$x" == "U" || "$y" == "U" || "$x$y" == "AA" || "$x$y" == "DD" ]]; then
            conflicted=$((conflicted + 1))
        else
            [[ "$x" != " " ]] && staged=$((staged + 1))
            [[ "$y" != " " ]] && modified=$((modified + 1))
        fi
    done < <(git -C "$repo" status --porcelain)
    [[ "$conflicted" -gt 0 ]] && details+=("$conflicted conflicted")
    [[ "$staged" -gt 0 ]] && details+=("$staged staged")
    [[ "$modified" -gt 0 ]] && details+=("$modified modified")
    [[ "$untracked" -gt 0 ]] && details+=("$untracked untracked")

    [[ -e "$fetch_failed_dir/$name" ]] && details+=("fetch failed")

    if [[ ${#details[@]} -eq 0 ]]; then
        status="✓ clean"
    else
        status="$(IFS=,; echo "${details[*]}" | sed 's/,/, /g')"
    fi
    report+="$(printf '%-22s %-14s %s' "$name" "$branch" "$status")"$'\n'
done
rm -rf "$fetch_failed_dir"

# Agent setup: only its problems are listed, the full output is available through setup.sh --check.
setup_problems="$("$SCRIPT_DIR/../setup.sh" --check | grep '^✗')"
if [[ -z "$setup_problems" ]]; then
    report+=$'\n'"✓ agent setup"$'\n'
else
    report+=$'\n'"Agent setup, run snap/agents/setup.sh:"$'\n'"$setup_problems"$'\n'
fi

if $AS_HOOK; then
    jq -n --arg report "$report" '{
        systemMessage: ("Workspace status\n" + $report),
        hookSpecificOutput: {
            hookEventName: "SessionStart",
            additionalContext: ("Status of the workspace repositories and agent setup at session start:\n" + $report)
        }
    }'
else
    printf '%s' "$report"
fi
