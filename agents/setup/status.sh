#!/usr/bin/env bash
set -uo pipefail

# Reports the status of SNAP for the folder a session starts in, as described in snap/docs/suite/agent-setup.md.
# Run by the status hook of each set-up project. It changes no file.
# Where the local settings give the project access to other repositories, as those of snap/ do for the packages, it adds
# the git status of each and problems with the setup of the machine.
# Usage: status.sh [--hook]
#   --hook  Print the report as Claude Code SessionStart hook JSON.
# The folder is `cwd` of the hook input on stdin, or the working folder without an input.

AS_HOOK=false
case "${1:-}" in
    "") ;;
    --hook) AS_HOOK=true ;;
    *) echo "Usage: $(basename "$0") [--hook]" >&2; exit 2 ;;
esac

SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SETUP_PROJECT="$SCRIPT_DIR/snap-setup/scripts/setup-project.sh"

# Bounds the fetch, so an unreachable remote does not hold up the session start.
FETCH_TIMEOUT_SECONDS=10

FOLDER=""
if [[ ! -t 0 ]]; then
    FOLDER="$(jq -r '.cwd // empty' 2> /dev/null)"
fi
[[ -n "$FOLDER" ]] || FOLDER="$(pwd)"
FOLDER="$(cd -P "$FOLDER" 2> /dev/null && pwd || echo "$FOLDER")"

# Fetches the repositories in parallel. A failed fetch leaves a file named after the index of the repository.
fetch() {
    local failed="$1" index=0 repo
    shift
    for repo in "$@"; do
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
            wait "$pid" || touch "$failed/$index"
            kill "$watchdog" 2>/dev/null
        ) 2>/dev/null &
        index=$((index + 1))
    done
    wait
}

# MARK: - Repositories

# The repositories of permissions.additionalDirectories in the local settings of the main worktree, which hold for every
# worktree, one per line.
listed_repositories() {
    local main dir
    main="$(git -C "$1" worktree list --porcelain 2>/dev/null | sed -n '1s/^worktree //p')"
    [[ -n "$main" && -f "$main/.claude/settings.local.json" ]] || return 0
    jq -r '.permissions.additionalDirectories[]?' "$main/.claude/settings.local.json" 2>/dev/null | while IFS= read -r dir; do
        [[ "$dir" == /* && -e "$dir/.git" ]] && echo "${dir%/}"
    done
}

# The git status of the repositories.
repositories_report() {
    local repos=("$@") dir failed index name details branch upstream ahead behind status line x y
    local staged modified untracked conflicted report=""
    failed="$(mktemp -d)"
    fetch "$failed" "${repos[@]}"

    index=0
    for dir in "${repos[@]}"; do
        name="$(basename "$dir")"
        details=()

        branch="$(git -C "$dir" symbolic-ref --short -q HEAD || echo "detached")"
        upstream="$(git -C "$dir" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)"

        if [[ -z "$upstream" ]]; then
            details+=("no upstream")
        else
            read -r ahead behind < <(git -C "$dir" rev-list --left-right --count HEAD...@{u})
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
        done < <(git -C "$dir" status --porcelain)
        [[ "$conflicted" -gt 0 ]] && details+=("$conflicted conflicted")
        [[ "$staged" -gt 0 ]] && details+=("$staged staged")
        [[ "$modified" -gt 0 ]] && details+=("$modified modified")
        [[ "$untracked" -gt 0 ]] && details+=("$untracked untracked")

        [[ -e "$failed/$index" ]] && details+=("fetch failed")
        index=$((index + 1))

        if [[ ${#details[@]} -eq 0 ]]; then
            status="✓ clean"
        else
            status="$(IFS=,; echo "${details[*]}" | sed 's/,/, /g')"
        fi
        report+="$(printf '%-22s %-14s %s' "$name" "$branch" "$status")"$'\n'
    done
    rm -rf "$failed"

    printf '%s' "$report"
}

# The problems with the setup of the machine. The full output is available through setup.sh --check.
machine_report() {
    local problems
    problems="$("$SCRIPT_DIR/../setup.sh" --check | grep '^✗')"
    if [[ -z "$problems" ]]; then
        echo "✓ The machine is set up."
    else
        echo "Setup of the machine, run $(dirname "$SCRIPT_DIR")/setup.sh:"
        echo "$problems"
    fi
}

# MARK: - Project

# Whether the checkout is behind its remote, after a fetch with a timeout. It never pulls.
checkout_report() {
    local checkout="$1" failed upstream behind
    failed="$(mktemp -d)"
    fetch "$failed" "$checkout"
    upstream="$(git -C "$checkout" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null)"
    if [[ -e "$failed/0" ]]; then
        echo "✗ The fetch of $checkout failed, so whether it is behind its remote is unknown."
    elif [[ -z "$upstream" ]]; then
        echo "The checkout $checkout has no upstream."
    else
        behind="$(git -C "$checkout" rev-list --count HEAD..@{u})"
        if [[ "$behind" -gt 0 ]]; then
            echo "✗ The checkout $checkout is $behind commit(s) behind $upstream. Pull it to update SNAP."
        else
            echo "✓ The checkout $checkout is up to date with $upstream."
        fi
    fi
    rm -rf "$failed"
}

# The state of the approval of the external imports, from the entry of the main worktree in ~/.claude.json.
approval_report() {
    local main listed file="$HOME/.claude.json" state
    listed="$(git -C "$1" worktree list --porcelain | sed -n '1s/^worktree //p')"
    main="$(cd -P "$listed" 2>/dev/null && pwd || echo "$listed")"
    if [[ ! -f "$file" ]]; then
        echo "The import of the layers is not approved yet. Choose \"Yes, allow external imports\" when a session asks."
        return
    fi
    state="$(jq -r --arg a "$main" --arg b "$listed" '
        (.projects[$a] // .projects[$b]) as $entry
        | if $entry == null or ($entry.hasTrustDialogAccepted != true and ($entry | has("hasClaudeMdExternalIncludesApproved") | not)) then "unanswered"
          elif ($entry | has("hasClaudeMdExternalIncludesApproved") | not) then "unknown"
          elif $entry.hasClaudeMdExternalIncludesApproved == true then "approved"
          elif $entry.hasClaudeMdExternalIncludesWarningShown == true then "declined"
          else "unanswered" end' "$file" 2>/dev/null)"
    case "$state" in
        approved) echo "✓ The import of the layers is approved." ;;
        declined) echo "✗ The import of the layers was declined, so the session has the skills of SNAP without its instructions. Run /snap-setup, so the next session asks again." ;;
        unanswered) echo "The import of the layers is not approved yet. Choose \"Yes, allow external imports\" when a session asks." ;;
        unknown) echo "✗ ~/.claude.json has no hasClaudeMdExternalIncludesApproved for the trusted folder $main. Its format may have changed, so the approval of the import is unknown." ;;
        *) echo "✗ ~/.claude.json could not be read, so the approval of the import is unknown." ;;
    esac
}

project_report() {
    local output state checkout
    output="$("$SETUP_PROJECT" --check "$FOLDER")"
    state="$(sed -n 's/^State: //p' <<< "$output" | head -n 1)"
    checkout="$(sed -n 's/^Checkout: //p' <<< "$output" | head -n 1)"
    grep -v '^State: \|^Checkout: ' <<< "$output"
    case "$state" in
        enabled)
            [[ -d "$checkout" ]] && checkout_report "$checkout"
            # An import that stays in the folder of the session needs no approval, such as that of snap/ from itself.
            [[ "$checkout/" == "$FOLDER/"* ]] || approval_report "$FOLDER"
            ;;
    esac
}

# MARK: - Output

title="SNAP status"
context="Status of SNAP at session start:"
report="$(project_report)"$'\n'

REPOSITORIES=()
while IFS= read -r repository; do REPOSITORIES+=("$repository"); done < <(listed_repositories "$FOLDER")
if [[ ${#REPOSITORIES[@]} -gt 0 ]]; then
    own="$(git -C "$FOLDER" rev-parse --show-toplevel)"
    report+=$'\n'"$(repositories_report "$own" "${REPOSITORIES[@]}")"$'\n\n'"$(machine_report)"$'\n'
fi

if $AS_HOOK; then
    jq -n --arg title "$title" --arg context "$context" --arg report "$report" '{
        systemMessage: ($title + "\n" + $report),
        hookSpecificOutput: {
            hookEventName: "SessionStart",
            additionalContext: ($context + "\n" + $report)
        }
    }'
else
    printf '%s' "$report"
fi
