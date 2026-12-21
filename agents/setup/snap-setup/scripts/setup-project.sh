#!/usr/bin/env bash
set -euo pipefail

# Sets up SNAP in one repository or worktree, as described in snap/docs/suite/agent-setup.md.
# Run by the skills snap-setup and snap-pipeline-branch, by setup.sh and by experiment.py:
# - Adds the imports of .snap/ to AGENTS.md, for the user to commit.
# - Links the instructions in .snap/ and the skills in .claude/skills/ to a checkout of snap/.
# - Adds the status hook to the local settings of the main worktree.
# - Resets a declined approval of the external imports, so the next session asks again.
# Usage: setup-project.sh [--check | --check-package] [--checkout <path>] [--keep-approval] [<folder>]
#   --check          Report the state of the folder and what differs from the set-up state, without changing anything.
#   --check-package  Exit with 0 only if the repository is a package of the suite, without changing anything.
#   --checkout path  The checkout of snap/ to point to, given as any folder inside it. With --check, the expected one.
#   --keep-approval  Leave a declined approval of the external imports in ~/.claude.json unchanged.
#   <folder>         A folder of the repository, the current folder by default.
#
# Each line of the report that starts with ✗ is a problem, which setup.sh --check lists. With --check, the line
# `Checkout: <path>` names the checkout an enabled project points to, which status.sh reads.

usage() { echo "Usage: $(basename "$0") [--check | --check-package] [--checkout <path>] [--keep-approval] [<folder>]" >&2; exit 2; }

CHECK_ONLY=false
CHECK_PACKAGE=false
KEEP_APPROVAL=false
CHECKOUT_ARGUMENT=""
FOLDER="."
while [[ $# -gt 0 ]]; do
    case "$1" in
        --check) CHECK_ONLY=true ;;
        --check-package) CHECK_PACKAGE=true ;;
        --keep-approval) KEEP_APPROVAL=true ;;
        --checkout) [[ $# -ge 2 ]] || usage; CHECKOUT_ARGUMENT="$2"; shift ;;
        -*) usage ;;
        *) FOLDER="$1" ;;
    esac
    shift
done

# Resolved, so a call through the link ~/.claude/skills/snap-setup finds the checkout the link points to.
SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OWN_CHECKOUT="$(cd -P "$SCRIPT_DIR/../../../.." && pwd)"

# The links of the skills are matched by this prefix, since every skill of the checkout starts with it.
SKILL_PREFIX="snap-"
SUITE_SKILL_PREFIX="snap-suite-"
# Identifies the status hook of SNAP among the other hooks of a settings file, whatever checkout it runs.
HOOK_MARKER="/agents/setup/status.sh"
EXCLUDE_ENTRIES=("/.snap/" "/.claude/skills/$SKILL_PREFIX*" "/.claude/settings.local.json")

PROBLEMS=0
CHANGED=false

changed() { echo "+ $1"; CHANGED=true; }
removed() { echo "- $1"; CHANGED=true; }
problem() { echo "✗ $1"; PROBLEMS=$((PROBLEMS + 1)); }

physical() { (cd -P "$1" 2>/dev/null && pwd); }

# Replaces the content of a file with the input once the input is complete. Keeps the permissions and a link.
write() {
    local temporary status=0
    temporary="$(mktemp)"
    { cat > "$temporary" && cat "$temporary" > "$1"; } || status=1
    rm -f "$temporary"
    return $status
}

# Quotes a value for a POSIX shell.
quoted() { printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"; }

# The path a link points to, with the given number of trailing components removed, resolved where it exists.
link_base() {
    local path count
    path="$(readlink "$1")"
    for ((count = 0; count < $2; count++)); do path="$(dirname "$path")"; done
    physical "$path" || echo "$path"
}

is_checkout() { [[ -n "$1" && -f "$1/agents/AGENTS-global.md" ]]; }

# The root of the checkout of snap/ that holds a folder, or nothing.
checkout_of() {
    local root
    root="$(git -C "$1" rev-parse --show-toplevel 2>/dev/null)" || return 0
    root="$(physical "$root")"
    is_checkout "$root" && echo "$root"
    return 0
}

# Compares remotes by host, owner and name, without the scheme, a user name or the suffix .git.
normalized_url() {
    local url="$1"
    url="${url#*://}"
    url="${url#*@}"
    url="${url%/}"
    url="${url%.git}"
    url="${url/://}"
    echo "$url" | tr '[:upper:]' '[:lower:]'
}

# The layers the AGENTS.md of a worktree imports, one per line.
imported_layers() {
    [[ -f "$1/AGENTS.md" ]] || return 0
    sed -n 's/^@\.snap\/\([^[:space:]]*\).*/\1/p' "$1/AGENTS.md"
}
imports_snap() { [[ -n "$(imported_layers "$1")" ]]; }
# A repository of the suite imports the suite layer.
imports_suite() { imported_layers "$1" | grep -xF "AGENTS-shared.md" > /dev/null; }

# MARK: - Repository

if ! TOP="$(git -C "$FOLDER" rev-parse --show-toplevel 2>/dev/null)"; then
    echo "✗ SNAP needs a git repository. $FOLDER is not inside one."
    exit 1
fi
TOP="$(physical "$TOP")"
MAIN_LISTED="$(git -C "$TOP" worktree list --porcelain | sed -n '1s/^worktree //p')"
MAIN="$(physical "$MAIN_LISTED")"
COMMON="$(git -C "$TOP" rev-parse --path-format=absolute --git-common-dir)"
IS_MAIN=false
[[ "$TOP" == "$MAIN" ]] && IS_MAIN=true
HOME_DIR="$(physical "$HOME" || echo "$HOME")"

# MARK: - Instruction files

# A CLAUDE.md, CLAUDE.local.md or .claude/CLAUDE.md keeps AGENTS.md from loading, unless the project's own file imports it.
report_instruction_files() {
    local name own=() dir path
    for name in CLAUDE.md CLAUDE.local.md .claude/CLAUDE.md; do
        [[ -f "$TOP/$name" ]] && own+=("$TOP/$name")
    done
    if [[ ${#own[@]} -gt 0 ]] && ! grep -Eq '^@(\./)?AGENTS\.md[[:space:]]*$' "${own[@]}"; then
        problem "${own[*]} keeps AGENTS.md from loading. Import @AGENTS.md there."
    fi
    dir="$(dirname "$TOP")"
    while true; do
        for name in CLAUDE.md CLAUDE.local.md .claude/CLAUDE.md; do
            path="$dir/$name"
            [[ -f "$path" ]] || continue
            # ~/.claude/CLAUDE.md is the user's file, which does not keep AGENTS.md out.
            [[ "$path" == "$HOME_DIR/.claude/CLAUDE.md" ]] && continue
            # A committed file of the main worktree does not reach a worktree below it.
            if [[ "$dir" == "$MAIN" ]] && git -C "$MAIN" ls-files --error-unmatch "$name" > /dev/null 2>&1; then
                continue
            fi
            problem "$path in a parent folder keeps AGENTS.md from loading."
        done
        [[ "$dir" == "/" ]] && break
        dir="$(dirname "$dir")"
    done
}

# MARK: - Approval

# Resets a declined approval of the external imports, so the next session asks again. Writes nothing else.
reset_approval() {
    local file="$HOME/.claude.json" key temporary
    $KEEP_APPROVAL && return 0
    [[ -f "$file" ]] || return 0
    jq -e 'type == "object"' "$file" > /dev/null 2>&1 || { problem "$file is no valid JSON, so a declined approval is not reset."; return 0; }
    key="$(jq -r --arg a "$MAIN" --arg b "$MAIN_LISTED" 'first((.projects // {}) | to_entries[]
        | select(.key == $a or .key == $b)
        | select(.value.hasClaudeMdExternalIncludesWarningShown == true and .value.hasClaudeMdExternalIncludesApproved == false)
        | .key) // empty' "$file")"
    [[ -n "$key" ]] || return 0
    temporary="$(mktemp "$file.XXXXXX")"
    jq --arg key "$key" '.projects[$key].hasClaudeMdExternalIncludesApproved = false
        | .projects[$key].hasClaudeMdExternalIncludesWarningShown = false' "$file" > "$temporary"
    mv "$temporary" "$file"
    changed "Reset the declined approval of the external imports of $key in ~/.claude.json, so the next session asks again."
}

# The answer to the approval, from the entry of the main worktree in ~/.claude.json: approved, declined, unanswered,
# unknown where a trusted folder lacks the key, or unreadable.
approval() {
    local file="$HOME/.claude.json"
    [[ -f "$file" ]] || { echo "unanswered"; return 0; }
    jq -er --arg a "$MAIN" --arg b "$MAIN_LISTED" '
        (.projects[$a] // .projects[$b] // {})
        | if .hasClaudeMdExternalIncludesApproved == true then "approved"
          elif .hasTrustDialogAccepted == true and (has("hasClaudeMdExternalIncludesApproved") | not) then "unknown"
          elif .hasClaudeMdExternalIncludesApproved == false and .hasClaudeMdExternalIncludesWarningShown == true then "declined"
          else "unanswered" end' "$file" 2> /dev/null || echo "unreadable"
}

# Whether a session in a folder needs the approval to import from a checkout. An import that stays in the folder of the
# session needs none, such as that of snap/ from itself.
needs_approval() { [[ "$2/" != "$1/"* ]]; }

report_approval() {
    case "$(approval)" in
        approved) echo "✓ The import of the layers is approved." ;;
        declined) problem "The import of the layers was declined, so a session has the skills of SNAP without its instructions. Run /snap-setup, so the next session asks again." ;;
        unanswered) echo "The import of the layers is not approved yet. Choose \"Yes, allow external imports\" when a session asks." ;;
        unknown) problem "~/.claude.json has no hasClaudeMdExternalIncludesApproved for the trusted folder $MAIN. Its format may have changed, so the approval of the import is unknown." ;;
        unreadable) problem "~/.claude.json could not be read, so the approval of the import is unknown." ;;
    esac
}

# MARK: - Checkout

# The checkout the layer links of a worktree point to, resolved where it exists, or nothing.
current_checkout() {
    local link="$1/.snap/AGENTS-global.md"
    [[ -L "$link" ]] && link_base "$link" 2
    return 0
}

if [[ -n "$CHECKOUT_ARGUMENT" ]]; then
    CHECKOUT="$(checkout_of "$CHECKOUT_ARGUMENT")"
    [[ -n "$CHECKOUT" ]] || { echo "$CHECKOUT_ARGUMENT is not inside a checkout of snap/." >&2; exit 2; }
else
    CHECKOUT="$(current_checkout "$TOP")"
    is_checkout "$CHECKOUT" || CHECKOUT="$OWN_CHECKOUT"
fi

# MARK: - Rules of a set-up project

# A package of the suite is listed in packages.json of the checkout. It decides which lines enabling a project adds.
# Once they are there, the import of the suite layer decides, as in imports_suite.
is_package() {
    local origin url
    origin="$(git -C "$TOP" remote get-url origin 2>/dev/null)" || return 1
    origin="$(normalized_url "$origin")"
    [[ -f "$1/packages.json" ]] || return 1
    while IFS= read -r url; do
        [[ "$(normalized_url "$url")" == "$origin" ]] && return 0
    done < <(jq -r '.packages[].url' "$1/packages.json")
    return 1
}

# The skills of a checkout that apply to a worktree, with those of the suite only in a repository of the suite.
applying_skills() {
    local folder name suite=false
    imports_suite "$2" && suite=true
    for folder in "$1"/agents/skills/"$SKILL_PREFIX"*/; do
        [[ -d "$folder" ]] || continue
        name="$(basename "$folder")"
        if [[ "$name" == "$SUITE_SKILL_PREFIX"* ]] && ! $suite; then continue; fi
        echo "$name"
    done
}

# The layers of a checkout that apply to a worktree: the global one, by which the checkout is found, and the imported ones.
applying_layers() {
    local name
    { echo "AGENTS-global.md"; imported_layers "$2"; } | sort -u | while IFS= read -r name; do
        if [[ -f "$1/agents/$name" ]]; then echo "$name"; fi
    done
}

# The lines enabling a project adds.
committed_lines() {
    echo "@.snap/AGENTS-global.md"
    if is_package "$CHECKOUT"; then echo "@.snap/AGENTS-shared.md"; fi
}

contains() {
    local needle="$1" item
    shift
    for item in "$@"; do [[ "$item" == "$needle" ]] && return 0; done
    return 1
}

hook_command() {
    local status="$1/agents/setup/status.sh" report missing
    report="✗ The status script $status does not exist. The checkout of snap/ moved: setup.sh and snap-setup set up its new place."
    missing="$(jq -cn --arg report "$report" '{
        systemMessage: ("SNAP status\n" + $report),
        hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: ("Status of SNAP at session start:\n" + $report)}
    }')"
    printf 'S=%s; if [ -x "$S" ]; then "$S" --hook; else printf %%s %s; fi' "$(quoted "$status")" "$(quoted "$missing")"
}

# Whether the settings file holds the status hook of the checkout and no other status hook of SNAP.
has_hook() {
    local file="$1/.claude/settings.local.json"
    [[ -s "$file" ]] || return 1
    jq -e --arg command "$2" --arg marker "$HOOK_MARKER" '
        ([.hooks.SessionStart[]?.hooks[]? | select(.command == $command)] | length) == 1
        and ([.hooks.SessionStart[]?.hooks[]? | select((.command // "") | contains($marker))] | length) == 1' \
        "$file" > /dev/null 2>&1
}

valid_settings() {
    local file="$1/.claude/settings.local.json"
    [[ ! -s "$file" ]] || jq -e 'type == "object"' "$file" > /dev/null 2>&1
}

# MARK: - Setup

add_lines() {
    local file="$TOP/AGENTS.md"
    imports_snap "$TOP" && return 0
    if [[ -s "$file" ]]; then
        { committed_lines; echo; cat "$file"; } | write "$file"
        changed "Added the lines of SNAP at the top of $file. Commit them."
    else
        committed_lines > "$file"
        changed "Created $file with the lines of SNAP. Commit it."
    fi
}

add_exclude_entries() {
    local file="$COMMON/info/exclude" entry
    mkdir -p "$(dirname "$file")"
    touch "$file"
    for entry in "${EXCLUDE_ENTRIES[@]}"; do
        grep -qxF "$entry" "$file" && continue
        echo "$entry" >> "$file"
        changed "Added $entry to $file."
    done
}

# Links a path to its target. Returns 0 only when it created or replaced the link.
link() {
    local path="$1" target="$2"
    [[ -L "$path" && "$(readlink "$path")" == "$target" ]] && return 1
    if [[ -e "$path" && ! -L "$path" ]]; then
        problem "$path is no link. Move it away and re-run."
        return 1
    fi
    ln -sfn "$target" "$path"
}

# Links the layers in .snap/ of a worktree.
link_layers() {
    local dir="$1" checkout="$2" previous name path layers=()
    if [[ -L "$dir/.snap" ]] || [[ -e "$dir/.snap" && ! -d "$dir/.snap" ]]; then
        problem "$dir/.snap is no folder. Move it away and re-run."
        return 0
    fi
    previous="$(current_checkout "$dir")"
    if [[ -n "$previous" && "$previous" != "$checkout" ]]; then
        changed "The checkout of $dir changes from $previous to $checkout."
    fi

    mkdir -p "$dir/.snap"
    while IFS= read -r name; do layers+=("$name"); done < <(applying_layers "$checkout" "$dir")
    for name in ${layers[@]+"${layers[@]}"}; do
        link "$dir/.snap/$name" "$checkout/agents/$name" && changed "Linked $dir/.snap/$name to $checkout/agents/$name."
    done
    for path in "$dir"/.snap/*; do
        [[ -L "$path" ]] || continue
        contains "$(basename "$path")" ${layers[@]+"${layers[@]}"} && continue
        rm "$path"
        removed "Removed $path, a layer that does not apply."
    done
}

# Links each skill in .claude/skills/ of a worktree, next to the skills of the project.
link_skills() {
    local dir="$1" checkout="$2" name path skills=() linked=()
    if [[ -L "$dir/.claude/skills" ]]; then
        problem "$dir/.claude/skills is a link. SNAP adds a link for each skill to a folder .claude/skills/."
        return 0
    fi

    mkdir -p "$dir/.claude/skills"
    while IFS= read -r name; do skills+=("$name"); done < <(applying_skills "$checkout" "$dir")
    for name in ${skills[@]+"${skills[@]}"}; do
        link "$dir/.claude/skills/$name" "$checkout/agents/skills/$name" && linked+=("$name")
    done
    if [[ ${#linked[@]} -gt 0 ]]; then
        changed "Linked ${#linked[@]} skill(s) in $dir/.claude/skills/ to $checkout/agents/skills/: ${linked[*]}."
    fi
    for path in "$dir"/.claude/skills/"$SKILL_PREFIX"*; do
        [[ -L "$path" ]] || continue
        contains "$(basename "$path")" ${skills[@]+"${skills[@]}"} && continue
        rm "$path"
        removed "Removed $path, a skill that does not exist or does not apply."
    done
}

# Adds the status hook of a checkout to the main worktree, which reaches every worktree, in place of one of another checkout.
add_hook() {
    local file="$MAIN/.claude/settings.local.json" command
    command="$(hook_command "$1")"
    has_hook "$MAIN" "$command" && return 0
    if ! valid_settings "$MAIN"; then
        problem "$file is no valid JSON object, so the status hook is not added. Fix it and re-run."
        return 0
    fi
    mkdir -p "$MAIN/.claude"
    { if [[ -s "$file" ]]; then cat "$file"; else echo '{}'; fi; } | jq --arg command "$command" --arg marker "$HOOK_MARKER" '
        .hooks = (.hooks // {})
        | .hooks.SessionStart = (
            [(.hooks.SessionStart // [])[]
                | .hooks = [(.hooks // [])[] | select((.command // "") | contains($marker) | not)]
                | select(.hooks | length > 0)]
            + [{hooks: [{type: "command", command: $command, timeout: 30, statusMessage: "Checking SNAP status..."}]}])' \
        | write "$file"
    changed "Added the status hook to $file."
}

# Sets up what a worktree needs of the main worktree, without changing the checkout the main worktree points to.
set_up_main() {
    local checkout
    checkout="$(current_checkout "$MAIN")"
    is_checkout "$checkout" || checkout="$OWN_CHECKOUT"
    # The branch of the main worktree may not enable SNAP yet, so its links would have no import.
    if imports_snap "$MAIN" && [[ ! -d "$MAIN/.snap" ]]; then
        link_layers "$MAIN" "$checkout"
        link_skills "$MAIN" "$checkout"
    fi
    add_hook "$checkout"
}

# MARK: - Check

check_layers() {
    local name path
    while IFS= read -r name; do
        [[ -e "$TOP/.snap/$name" ]] || problem ".snap/$name, imported by AGENTS.md, is missing or dangling. Run /snap-setup."
    done < <(imported_layers "$TOP")
    for path in "$TOP"/.snap/*; do
        [[ -L "$path" && ! -e "$path" ]] && problem ".snap/$(basename "$path") points to $(readlink "$path"), which does not exist."
    done
    return 0
}

check_skills() {
    local checkout="$1" name path base skills=()
    while IFS= read -r name; do skills+=("$name"); done < <(applying_skills "$checkout" "$TOP")
    for name in ${skills[@]+"${skills[@]}"}; do
        [[ -L "$TOP/.claude/skills/$name" ]] || problem "The skill $name has no link in .claude/skills/. Run /snap-setup."
    done
    for path in "$TOP"/.claude/skills/"$SKILL_PREFIX"*; do
        [[ -L "$path" ]] || continue
        name="$(basename "$path")"
        if [[ ! -e "$path" ]]; then
            problem ".claude/skills/$name points to $(readlink "$path"), which does not exist. Run /snap-setup."
            continue
        fi
        base="$(link_base "$path" 3)"
        if [[ "$base" != "$checkout" ]]; then
            problem ".claude/skills/$name points to $base, .snap/ to $checkout."
        elif ! contains "$name" ${skills[@]+"${skills[@]}"}; then
            problem ".claude/skills/$name is a skill that does not apply to the project. Run /snap-setup."
        fi
    done
}

check_exclude_entries() {
    local entry
    for entry in "${EXCLUDE_ENTRIES[@]}"; do
        grep -qxF "$entry" "$COMMON/info/exclude" 2> /dev/null || problem "$entry is missing from the exclude list of git. Run /snap-setup."
    done
}

check_enabled() {
    local checkout
    checkout="$(current_checkout "$TOP")"
    if is_checkout "$checkout"; then
        echo "Checkout: $checkout"
        echo "SNAP is enabled for this project, with the checkout $checkout."
        if [[ -n "$CHECKOUT_ARGUMENT" && "$checkout" != "$CHECKOUT" ]]; then
            problem "The project points to $checkout, not to $CHECKOUT."
        fi
        check_skills "$checkout"
        if $IS_MAIN && ! has_hook "$TOP" "$(hook_command "$checkout")"; then
            problem "The status hook of $checkout is missing from .claude/settings.local.json. Run /snap-setup."
        fi
    else
        problem "SNAP is enabled for this project, but the checkout ${checkout:-of .snap/} does not exist. Run /snap-setup to point the project to a checkout."
    fi
    check_layers
    check_exclude_entries
    report_instruction_files
    [[ $PROBLEMS -eq 0 ]] && echo "✓ The local files are set up."
    if is_checkout "$checkout" && needs_approval "$(physical "$FOLDER")" "$checkout"; then report_approval; fi
}

check() {
    if imports_snap "$TOP" && [[ -d "$TOP/.snap" ]]; then
        check_enabled
    else
        if imports_snap "$TOP"; then
            problem "This project uses SNAP, but it is not set up here. /snap-setup sets it up."
        elif [[ -d "$TOP/.snap" ]]; then
            problem "This project has a .snap/, but its AGENTS.md does not import it, so a session has no instructions of SNAP. Run /snap-setup to add the import, or remove .snap/ if the project does not use SNAP."
        else
            problem "SNAP is not enabled for this project. /snap-setup enables it."
        fi
        report_instruction_files
    fi
    [[ $PROBLEMS -eq 0 ]]
}

if $CHECK_PACKAGE; then
    is_package "$CHECKOUT"
    exit
fi
if $CHECK_ONLY; then
    check
    exit
fi

# MARK: - Main

report_instruction_files
add_lines
$IS_MAIN || set_up_main
link_layers "$TOP" "$CHECKOUT"
link_skills "$TOP" "$CHECKOUT"
$IS_MAIN && add_hook "$CHECKOUT"
add_exclude_entries

reset_approval

answer="approved"
needs_approval "$TOP" "$CHECKOUT" && answer="$(approval)"
if [[ "$answer" == "declined" ]]; then
    # Claude Code does not ask again after a declined answer, so no dialog follows.
    report_approval
elif $CHANGED && [[ "$answer" != "approved" ]]; then
    echo "The next session asks \"Allow external CLAUDE.md file imports?\". Choose \"Yes, allow external imports\", so it loads the layers of $CHECKOUT."
elif ! $CHANGED && [[ $PROBLEMS -eq 0 ]]; then
    echo "✓ $TOP is set up with $CHECKOUT. Nothing to change."
fi
[[ $PROBLEMS -eq 0 ]]
