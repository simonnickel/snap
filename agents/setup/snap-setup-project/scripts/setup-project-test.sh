#!/usr/bin/env bash
set -uo pipefail

# Tests setup-project.sh in a temporary workspace, as described in snap/agents/setup/test-fixture.sh.
# Usage: setup-project-test.sh

source "$(dirname "${BASH_SOURCE[0]}")/../../test-fixture.sh"

test_approval() {
    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: true}'
    run "$SETUP_PROJECT" --check "$CORE"
    check "An approved import is reported" has "✓ The import of the layers is approved."
    write_approval '{hasTrustDialogAccepted: true}'
    run "$SETUP_PROJECT" --check "$CORE"
    check "A missing key is reported" has "Its format may have changed"
    run "$SETUP_PROJECT" "$CORE"
    check "Setting up reports it instead of announcing a question" eval 'has "Its format may have changed" && lacks "The next session asks"'
    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: false}'
    run "$SETUP_PROJECT" --check "$CORE"
    check "An unanswered approval is reported" has "not approved yet"
    check "An unanswered approval is no problem" succeeds

    write_approval '{hasTrustDialogAccepted: true, hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: true}'
    run "$SETUP_PROJECT" --keep-approval "$CORE"
    check "--keep-approval reports a declined approval" has "was declined"
    check "--keep-approval keeps it" json "$CLAUDE_JSON" '.projects[].hasClaudeMdExternalIncludesWarningShown'
    run "$SETUP_PROJECT" "$CORE"
    check "Setting up resets a declined approval" json "$CLAUDE_JSON" '.projects[].hasClaudeMdExternalIncludesWarningShown == false'
    check "It announces the question of the next session" has "The next session asks"
    check "It keeps the rest of the file" json "$CLAUDE_JSON" '.other == 1'
    run "$SETUP_PROJECT" "$CORE"
    check "A run without a change repeats it" has "Nothing to change." "The next session asks"

    write_approval '{hasClaudeMdExternalIncludesApproved: false, hasClaudeMdExternalIncludesWarningShown: true}'
    mv "$CLAUDE_JSON" "$ROOT/linked.json"
    ln -s "$ROOT/linked.json" "$CLAUDE_JSON"
    run "$SETUP_PROJECT" "$CORE"
    check "A linked file stays a link" test -L "$CLAUDE_JSON"
    check "The file it points to is reset" json "$ROOT/linked.json" '.projects[].hasClaudeMdExternalIncludesWarningShown == false'
    rm "$CLAUDE_JSON"

    echo '{' > "$CLAUDE_JSON"
    run "$SETUP_PROJECT" --check "$CORE"
    check "An unreadable file is reported" has "could not be read"
    run "$SETUP_PROJECT" "$CORE"
    check "Setting up reports it once and announces no question" \
        eval 'has "could not be read" && lacks "The next session asks" && test "$(grep -c "^✗" <<< "$OUTPUT")" = 1'
    rm "$CLAUDE_JSON"
}

test_enabling() {
    local project="$WORKSPACE/project" file="$WORKSPACE/project/AGENTS.md"
    chmod 644 "$file"
    run "$SETUP_PROJECT" "$project"
    check "The import is added above the content" \
        test "$(cat "$file")" = "$(printf '@.snap/AGENTS-global.md\n\n# Project')"
    check "The permissions of the file are kept" test "$(stat -f %Lp "$file")" = 644
    run "$SETUP_PROJECT" "$project" "$CORE"
    check "A second folder is rejected" has "Usage: setup-project.sh"
    check "A project outside the suite gets no suite skill" not test -e "$project/.claude/skills/snap-suite-audit"

    project="$WORKSPACE/not-enabled"
    echo "Text" > "$project/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "A CLAUDE.md of a project without SNAP is not reported" lacks "keeps AGENTS.md from loading"
    rm "$project/CLAUDE.md"
    git -C "$project" worktree add -q -b enable "$project/.worktrees/enable"
    run "$SETUP_PROJECT" "$project/.worktrees/enable"
    check "A worktree is enabled" test -L "$project/.worktrees/enable/.snap/AGENTS-global.md"
    check "Its main worktree stays as it is" not test -e "$project/.snap" -o -e "$project/.claude"
}

# The files a project has on its own.
test_own_files() {
    local project="$WORKSPACE/own"
    create_repository "$project" "$ROOT/project.md"
    mkdir -p "$project/.claude/skills" "$project/skills/own"
    ln -s ../../skills/own "$project/.claude/skills/snap-own"
    ln -s ../../skills/own "$project/.claude/skills/snap-reflect"
    printf 'own' > "$project/.git/info/exclude"
    run "$SETUP_PROJECT" "$project"
    check "An exclude entry of the user without a line break is kept" grep -qx own "$project/.git/info/exclude"
    check "A link of the project is kept" test -L "$project/.claude/skills/snap-own"
    check "A link of the project with the name of a skill of SNAP is reported" has "snap-reflect is no link into a checkout"
    check "It is kept as well" links_to "$project/.claude/skills/snap-reflect" ../../skills/own
    rm "$project/.claude/skills/snap-reflect" "$project/.claude/skills/snap-own"

    mkdir "$project/.claude/skills/snap-own"
    echo "Skill" > "$project/.claude/skills/snap-own/SKILL.md"
    rm "$project/AGENTS.md"
    run "$SETUP_PROJECT" "$project"
    check "A missing AGENTS.md is created" test "$(cat "$project/AGENTS.md")" = "@.snap/AGENTS-global.md"
    OUTPUT="$(git -C "$project" status --short -uall)"
    check "Git shows only the import and the skill of the project" \
        test "$OUTPUT" = "$(printf ' M AGENTS.md\n?? .claude/skills/snap-own/SKILL.md')"

    echo "Text" > "$project/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "A CLAUDE.md without the import is reported" has "$project/CLAUDE.md keeps AGENTS.md from loading"
    echo "@AGENTS.md" > "$project/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "A CLAUDE.md with the import is fine" succeeds
    echo "Follow @AGENTS.md for all rules." > "$project/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "An import within a sentence is fine" succeeds
    printf 'Mentions `@AGENTS.md` only.\n\n```\n@AGENTS.md\n```\n' > "$project/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "A mention in code is no import" has "$project/CLAUDE.md keeps AGENTS.md from loading"
    ln -sf AGENTS.md "$project/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "A CLAUDE.md that links to AGENTS.md is fine" succeeds
    rm "$project/CLAUDE.md"
    echo "@../AGENTS.md" > "$project/.claude/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "The import of .claude/CLAUDE.md is relative to its folder" succeeds
    echo "@AGENTS.md" > "$project/.claude/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$project"
    check "An import that leads nowhere is reported" has ".claude/CLAUDE.md keeps AGENTS.md from loading"
    rm "$project/.claude/CLAUDE.md"
}

test_worktrees_of_snap() {
    local worktree="$SNAP/.worktrees/branch"
    git -C "$SNAP" worktree add -q -b branch "$worktree"
    run "$SETUP_PROJECT" --keep-approval --checkout "$worktree/docs" "$worktree"
    check "A worktree can read itself" links_to "$worktree/.snap/AGENTS-global.md" "$worktree/agents/AGENTS-global.md"
    check "It needs no approval then" lacks "The next session asks"
    check "The main worktree still reads itself" \
        links_to "$SNAP/.snap/AGENTS-global.md" "$SNAP/agents/AGENTS-global.md"
    run "$SETUP_PROJECT" --checkout "$SNAP" "$worktree"
    check "A change of the checkout is reported" has "changes from $worktree to $SNAP" "The next session asks"
}

test_repair() {
    rm "$STYLE/.claude/skills/snap-reflect"
    ln -s /nowhere/agents/skills/snap-old "$STYLE/.claude/skills/snap-old"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "Broken links of skills are reported" has "has no link to $SNAP/agents/skills for: snap-reflect." "do not apply: snap-old."
    check "--check leaves them as they are" not test -e "$STYLE/.claude/skills/snap-reflect" -o ! -L "$STYLE/.claude/skills/snap-old"

    run "$SETUP_PROJECT" "$STYLE"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "Setting up again repairs the links" has "✓ The local files are set up."

    ln -sfn "$ROOT/gone/agents/AGENTS-global.md" "$STYLE/.snap/AGENTS-global.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A checkout that is gone is reported" has "$ROOT/gone does not exist"
    check "It is reported only once" test "$(grep -c '^✗' <<< "$OUTPUT")" = 1
    run "$SETUP_PROJECT" "$STYLE"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "Setting up again points to an existing checkout" has "✓ The local files are set up."

    echo "Text" > "$WORKSPACE/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A CLAUDE.md that keeps AGENTS.md from loading is reported" has "$WORKSPACE/CLAUDE.md in a parent folder"
    echo "@AGENTS.md" > "$CORE/CLAUDE.md"
    run "$SETUP_PROJECT" --check "$CORE"
    check "It is fine where the project's own CLAUDE.md imports AGENTS.md" lacks "keeps AGENTS.md from loading"
    rm "$CORE/CLAUDE.md"
    rm "$WORKSPACE/CLAUDE.md"

    echo "@.snap/AGENTS-suite.md" > "$STYLE/AGENTS.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A missing import of the global layer is reported" has "AGENTS.md does not import the global layer"
    git -C "$STYLE" checkout -q AGENTS.md

    echo "@.snap/AGENTS-gone.md" >> "$STYLE/AGENTS.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "An import the checkout does not have is reported" has "AGENTS.md imports .snap/AGENTS-gone.md"

    echo "# Package" > "$STYLE/AGENTS.md"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A missing import is reported" has "its AGENTS.md does not import it"
    git -C "$STYLE" checkout -q AGENTS.md
    rm -rf "$STYLE/.snap"
    run "$SETUP_PROJECT" --check "$STYLE"
    check "A clone that is not set up is reported" has "it is not set up here"
}

create_fixture
for repository in "$SNAP" "$CORE" "$STYLE"; do
    "$SETUP_PROJECT" "$repository" > /dev/null
done
test_approval
test_enabling
test_own_files
test_worktrees_of_snap
test_repair
finish
