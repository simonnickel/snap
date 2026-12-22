#!/usr/bin/env bash
set -euo pipefail

# Sets up SNAP in one repository or worktree, as described in snap/docs/suite/agent-setup.md.
# Run by the skills snap-setup-project and snap-pipeline-branch, by setup-suite.sh and by experiment.py. With --check,
# also run by status-project.sh at the start of a session:
# - Adds the import of the global layer to AGENTS.md where it imports nothing from .snap/, for the user to commit.
# - Links the instructions in .snap/ and the skills in .claude/skills/ to a checkout of snap/.
# - Resets a declined approval of the external imports, so the next session asks again.
# After changing it, run the tests of setup-suite.sh and experiment.py as well, since these call it.
# Usage: setup-project.sh [--check] [--checkout <path>] [--keep-approval] [<folder>]
#   --check         Report the state of the folder and what differs from the set-up state, without changing anything.
#   --checkout path The checkout of snap/ to point to, given as any folder inside it. With --check, the expected one.
#   --keep-approval Leave a declined approval of the external imports in ~/.claude.json unchanged.
#   <folder>        A folder of the repository, the current folder by default.
#
# Each line of the report that starts with ✗ is a problem, which setup-suite.sh --check lists. With --check, the line
# `Checkout: <path>` names the checkout an enabled project points to, which status-project.sh reads.

usage() { echo "Usage: $(basename "$0") [--check] [--checkout <path>] [--keep-approval] [<folder>]" >&2; exit 2; }

CHECK_ONLY=false
KEEP_APPROVAL=false
CHECKOUT_ARGUMENT=""
FOLDER=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        --check) CHECK_ONLY=true ;;
        --keep-approval) KEEP_APPROVAL=true ;;
        --checkout) [[ $# -ge 2 ]] || usage; CHECKOUT_ARGUMENT="$2"; shift ;;
        -*) usage ;;
        *) [[ -z "$FOLDER" ]] || usage; FOLDER="$1" ;;
    esac
    shift
done
FOLDER="${FOLDER:-.}"

# Resolved, so a call through the link ~/.claude/skills/snap-setup-project finds the checkout the link points to.
SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OWN_CHECKOUT="$(cd -P "$SCRIPT_DIR/../../../.." && pwd)"

# The links of the skills are matched by this prefix, since every skill of the checkout starts with it.
SKILL_PREFIX="snap-"
SUITE_SKILL_PREFIX="snap-suite-"
# The last entry brings back a folder, which is a skill of the project, since the skills of SNAP are links.
EXCLUDE_ENTRIES=("/.snap/" "/.claude/skills/$SKILL_PREFIX*" "!/.claude/skills/$SKILL_PREFIX*/")

PROBLEMS=0
CHANGED=false

ok() { echo "✓ $1"; }
changed() { echo "+ $1"; CHANGED=true; }
problem() { echo "✗ $1"; PROBLEMS=$((PROBLEMS + 1)); }

physical() { (cd -P "$1" 2>/dev/null && pwd); }

is_checkout() { [[ -n "$1" && -f "$1/agents/AGENTS-global.md" ]]; }

# The root of the checkout of snap/ that holds a folder, or nothing.
checkout_of() {
    local root
    root="$(git -C "$1" rev-parse --show-toplevel 2>/dev/null)" || return 0
    root="$(physical "$root")"
    is_checkout "$root" && echo "$root"
    return 0
}

# MARK: - Repository

if ! TOP="$(git -C "$FOLDER" rev-parse --show-toplevel 2>/dev/null)"; then
    echo "✗ SNAP needs a git repository. $FOLDER is not inside one."
    exit 1
fi
TOP="$(physical "$TOP")"
MAIN_LISTED="$(git -C "$TOP" worktree list --porcelain | sed -n '1s/^worktree //p')"
MAIN="$(physical "$MAIN_LISTED")"
COMMON="$(git -C "$TOP" rev-parse --path-format=absolute --git-common-dir)"
HOME_DIR="$(physical "$HOME" || echo "$HOME")"

# The layers AGENTS.md imports, one per line.
imported_layers() {
    [[ -f "$TOP/AGENTS.md" ]] || return 0
    sed -n 's/^@\.snap\/\([^[:space:]]*\).*/\1/p' "$TOP/AGENTS.md"
}
imports_snap() { [[ -n "$(imported_layers)" ]]; }
# Whether the project imports the suite layer, which also brings the skills of the suite.
imports_suite() { imported_layers | grep -xF "AGENTS-suite.md" > /dev/null; }

# MARK: - Instruction files

# Whether a file imports a path, given as a regular expression, anywhere in its text. Claude Code ignores an import in a
# code span or a code block.
imports_path() {
    awk '/^[[:space:]]*```/ { code = !code; next } !code { gsub(/`[^`]*`/, ""); print }' "$1" \
        | grep -E "(^|[[:space:]])@(\./)?$2([[:space:]]|\$)" > /dev/null
}

# A CLAUDE.md, CLAUDE.local.md or .claude/CLAUDE.md keeps AGENTS.md from loading, unless the project's own file imports it.
report_instruction_files() {
    local name own=() imported=false import dir path
    for name in CLAUDE.md CLAUDE.local.md .claude/CLAUDE.md; do
        path="$TOP/$name"
        [[ -f "$path" ]] || continue
        own+=("$path")
        # An import is relative to its file.
        import="AGENTS\.md"
        [[ "$name" == .claude/* ]] && import="\.\./AGENTS\.md"
        # A link to AGENTS.md has the same content.
        if [[ "$path" -ef "$TOP/AGENTS.md" ]] || imports_path "$path" "$import"; then imported=true; fi
    done
    if [[ ${#own[@]} -gt 0 ]] && ! $imported; then
        problem "${own[*]} keeps AGENTS.md from loading. Import it there with @AGENTS.md, or @../AGENTS.md in .claude/."
    fi
    # The import loads AGENTS.md whatever a parent folder holds.
    $imported && return 0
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
    # Resolved, since replacing a link would leave the file it points to unchanged.
    file="$(readlink -f "$file")"
    # The setup reports a file that is no valid JSON with the state of the approval.
    jq -e 'type == "object"' "$file" > /dev/null 2>&1 || return 0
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
        approved) ok "The import of the layers is approved." ;;
        declined) problem "The import of the layers was declined, so a session has the skills of SNAP without its instructions. Run /snap-setup-project, so the next session asks again." ;;
        unanswered) echo "The import of the layers is not approved yet. Choose \"Yes, allow external imports\" when a session asks." ;;
        unknown) problem "~/.claude.json has no hasClaudeMdExternalIncludesApproved for the trusted folder $MAIN. Its format may have changed, so the approval of the import is unknown." ;;
        unreadable) problem "~/.claude.json could not be read, so the approval of the import is unknown." ;;
    esac
}

# MARK: - Checkout

# The checkout the project points to, resolved where it exists, or nothing.
CURRENT=""
if [[ -L "$TOP/.snap/AGENTS-global.md" ]]; then
    CURRENT="$(dirname "$(dirname "$(readlink "$TOP/.snap/AGENTS-global.md")")")"
    CURRENT="$(physical "$CURRENT" || echo "$CURRENT")"
fi

if [[ -n "$CHECKOUT_ARGUMENT" ]]; then
    CHECKOUT="$(checkout_of "$CHECKOUT_ARGUMENT")"
    [[ -n "$CHECKOUT" ]] || { echo "$CHECKOUT_ARGUMENT is not inside a checkout of snap/." >&2; exit 2; }
else
    CHECKOUT="$CURRENT"
    is_checkout "$CHECKOUT" || CHECKOUT="$OWN_CHECKOUT"
fi

# MARK: - Rules of a set-up project

# The skills of the checkout that apply to the project, with those of the suite only where the project imports the suite
# layer.
applying_skills() {
    local folder name suite=false
    imports_suite && suite=true
    for folder in "$CHECKOUT"/agents/skills/"$SKILL_PREFIX"*/; do
        [[ -d "$folder" ]] || continue
        name="$(basename "$folder")"
        if [[ "$name" == "$SUITE_SKILL_PREFIX"* ]] && ! $suite; then continue; fi
        echo "$name"
    done
}

# The layers of the checkout that apply to the project: the global one, by which the checkout is found, and the imported
# ones.
applying_layers() {
    local name
    { echo "AGENTS-global.md"; imported_layers; } | sort -u | while IFS= read -r name; do
        if [[ -f "$CHECKOUT/agents/$name" ]]; then echo "$name"; fi
    done
}

contains() {
    local needle="$1" item
    shift
    for item in "$@"; do [[ "$item" == "$needle" ]] && return 0; done
    return 1
}

# MARK: - Steps

# With --check, reports a deviation from the rules as a problem. Otherwise reports its fix and returns 0, so the caller
# makes it.
fixes() {
    local deviation="$1" fix="$2"
    if $CHECK_ONLY; then
        problem "$deviation Run /snap-setup-project."
        return 1
    fi
    changed "$fix"
}

add_import() {
    local file="$TOP/AGENTS.md" line="@.snap/AGENTS-global.md" content
    imports_snap && return 0
    if [[ -s "$file" ]]; then
        content="$(cat "$file")"
        printf '%s\n\n%s\n' "$line" "$content" > "$file"
        changed "Added the import of SNAP at the top of $file. Commit it."
    else
        echo "$line" > "$file"
        changed "Created $file with the import of SNAP. Commit it."
    fi
}

report_missing_layers() {
    local name
    if ! imported_layers | grep -xF "AGENTS-global.md" > /dev/null; then
        problem "AGENTS.md does not import the global layer. Add @.snap/AGENTS-global.md at its top and commit it."
    fi
    while IFS= read -r name; do
        [[ -f "$CHECKOUT/agents/$name" ]] || problem "AGENTS.md imports .snap/$name, which $CHECKOUT does not have."
    done < <(imported_layers)
}

# Links names in a folder to the same names in a source folder, and removes other links into a checkout that match the
# pattern.
sync_links() {
    local dir="$1" source="$2" pattern="$3" own name path outdated=() unused=()
    shift 3
    if [[ -L "$dir" || ( -e "$dir" && ! -d "$dir" ) ]]; then
        problem "$dir is no folder. Move it away and re-run."
        return 0
    fi
    # What the target of a link into any checkout ends with. Another link belongs to the project.
    own="${source#"$CHECKOUT"}"
    for name in "$@"; do
        path="$dir/$name"
        if [[ -e "$path" || -L "$path" ]] && [[ "$(readlink "$path")" != *"$own/$name" ]]; then
            problem "$path is no link into a checkout of snap/. Move it away and re-run."
        elif [[ "$(readlink "$path")" != "$source/$name" ]]; then
            outdated+=("$name")
        fi
    done
    for path in "$dir"/$pattern; do
        name="$(basename "$path")"
        if [[ "$(readlink "$path")" == *"$own/$name" ]] && ! contains "$name" "$@"; then unused+=("$name"); fi
    done

    if [[ ${#outdated[@]} -gt 0 ]] &&
        fixes "$dir has no link to $source for: ${outdated[*]}." "Linked in $dir to $source: ${outdated[*]}."; then
        mkdir -p "$dir"
        for name in "${outdated[@]}"; do ln -sfn "$source/$name" "$dir/$name"; done
    fi
    if [[ ${#unused[@]} -gt 0 ]] &&
        fixes "$dir has links that do not exist in $source or do not apply: ${unused[*]}." "Removed from $dir: ${unused[*]}."; then
        for name in "${unused[@]}"; do rm "$dir/$name"; done
    fi
}

sync_layers() {
    local name names=()
    while IFS= read -r name; do names+=("$name"); done < <(applying_layers)
    sync_links "$TOP/.snap" "$CHECKOUT/agents" "*" ${names[@]+"${names[@]}"}
}

# Next to the skills the project defines itself.
sync_skills() {
    local name names=()
    while IFS= read -r name; do names+=("$name"); done < <(applying_skills)
    sync_links "$TOP/.claude/skills" "$CHECKOUT/agents/skills" "$SKILL_PREFIX*" ${names[@]+"${names[@]}"}
}

sync_exclude_entries() {
    local file="$COMMON/info/exclude" entry
    for entry in "${EXCLUDE_ENTRIES[@]}"; do
        grep -qxF "$entry" "$file" 2> /dev/null && continue
        if fixes "$entry is missing from $file." "Added $entry to $file."; then
            mkdir -p "$(dirname "$file")"
            # The last line of the user may have no line break.
            if [[ -n "$(tail -c 1 "$file" 2> /dev/null)" ]]; then echo >> "$file"; fi
            echo "$entry" >> "$file"
        fi
    done
}

# The steps for which --check reports what the setup would change.
sync() {
    report_missing_layers
    sync_layers
    sync_skills
    sync_exclude_entries
}

# MARK: - Check

check() {
    if imports_snap && [[ -d "$TOP/.snap" ]]; then
        if is_checkout "$CURRENT"; then
            echo "Checkout: $CURRENT"
            echo "SNAP is enabled for this project, with the checkout $CURRENT."
            if [[ -n "$CHECKOUT_ARGUMENT" && "$CURRENT" != "$CHECKOUT" ]]; then
                problem "The project points to $CURRENT, not to $CHECKOUT."
            fi
            # The links are compared with the checkout the project points to, so another expected one is reported once.
            CHECKOUT="$CURRENT"
            sync
        else
            problem "SNAP is enabled for this project, but the checkout ${CURRENT:-of .snap/} does not exist. Run /snap-setup-project to point the project to a checkout."
        fi
        report_instruction_files
        [[ $PROBLEMS -eq 0 ]] && ok "The local files are set up."
        if is_checkout "$CURRENT" && needs_approval "$(physical "$FOLDER")" "$CURRENT"; then report_approval; fi
        return 0
    fi

    if imports_snap; then
        problem "This project uses SNAP, but it is not set up here. /snap-setup-project sets it up."
        report_instruction_files
    elif [[ -d "$TOP/.snap" ]]; then
        problem "This project has a .snap/, but its AGENTS.md does not import it, so a session has no instructions of SNAP. Run /snap-setup-project to add the import, or remove .snap/ if the project does not use SNAP."
    else
        problem "SNAP is not enabled for this project. /snap-setup-project enables it."
    fi
}

# MARK: - Setup

set_up() {
    local answer="approved"
    report_instruction_files
    add_import
    if [[ -n "$CURRENT" && "$CURRENT" != "$CHECKOUT" ]]; then
        changed "The checkout of $TOP changes from $CURRENT to $CHECKOUT."
    fi
    sync
    reset_approval

    needs_approval "$TOP" "$CHECKOUT" && answer="$(approval)"
    if [[ "$answer" != "approved" && "$answer" != "unanswered" ]]; then
        # Claude Code does not ask again after a declined answer, and whether it asks is unknown in the other cases.
        report_approval
        return 0
    fi
    if ! $CHANGED && [[ $PROBLEMS -eq 0 ]]; then
        ok "$TOP is set up with $CHECKOUT. Nothing to change."
    fi
    if [[ "$answer" == "unanswered" ]]; then
        echo "The next session asks \"Allow external CLAUDE.md file imports?\". Choose \"Yes, allow external imports\", so it loads the layers of $CHECKOUT."
    fi
}

if $CHECK_ONLY; then check; else set_up; fi
[[ $PROBLEMS -eq 0 ]]
