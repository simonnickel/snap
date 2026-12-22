# What the tests of the scripts that set up SNAP share: a temporary workspace and the functions to check a script in it.
# Sourced by setup-machine-test.sh, setup-suite-test.sh, status-suite-test.sh, setup-project-test.sh and
# experiment-test.sh. It checks nothing itself.
#
# It copies this checkout, including uncommitted changes and new files, into a temporary folder with a home folder and
# packages of its own, and removes the folder at the end. A test changes nothing outside of it, uses no network and
# starts no session of Claude Code. Each test has a folder of its own, so the tests can run at the same time.
#
# A test calls `create_fixture` first and `finish` last, which prints the result and fails if a check failed. Each
# failed check is printed with the output it checked.

SOURCE="$(cd -P "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TEMPORARY="$(mktemp -d)" && TEMPORARY="$(cd -P "$TEMPORARY" && pwd)" || exit 1
trap 'rm -rf "$TEMPORARY"' EXIT

# The space and the quote test that the scripts quote their paths.
ROOT="$TEMPORARY/it's a test"
WORKSPACE="$ROOT/workspace"
SNAP="$WORKSPACE/snap"
CORE="$WORKSPACE/snap-core"
STYLE="$WORKSPACE/snap-style"
REMOTES="$ROOT/remotes"
SETUP_MACHINE="$SNAP/agents/setup/setup-machine.sh"
SETUP_SUITE="$SNAP/agents/setup/setup-suite.sh"
SETUP_PROJECT="$SNAP/agents/setup/snap-setup-project/scripts/setup-project.sh"
EXPERIMENT="$SNAP/agents/skills/snap-pipeline-experiment/scripts/experiment.py"

export HOME="$ROOT/home"
# Without the Git settings of the user, and without the variables that point Git to a repository, such as the ones it sets
# for a hook. They would direct the commands of a test to that repository.
unset XDG_CONFIG_HOME GIT_CONFIG_GLOBAL $(git rev-parse --local-env-vars)
CLAUDE_JSON="$HOME/.claude.json"
# An author for the commits, and no way to reach GitHub over HTTPS or SSH. The maintenance Git starts in the background
# after a commit is off, since it removes objects while a clone copies them. The advice of Git is off for a checkout with
# a detached HEAD, such as a review worktree.
export GIT_CONFIG_COUNT=6 \
    GIT_CONFIG_KEY_0=user.email GIT_CONFIG_VALUE_0=test@example.com \
    GIT_CONFIG_KEY_1=user.name GIT_CONFIG_VALUE_1=Test \
    GIT_CONFIG_KEY_2=http.proxy GIT_CONFIG_VALUE_2=http://127.0.0.1:1 \
    GIT_CONFIG_KEY_3=maintenance.auto GIT_CONFIG_VALUE_3=false \
    GIT_CONFIG_KEY_4=gc.auto GIT_CONFIG_VALUE_4=0 \
    GIT_CONFIG_KEY_5=advice.detachedHead GIT_CONFIG_VALUE_5=false \
    GIT_SSH_COMMAND=false

# MARK: - Checks

CHECKS=0
FAILED=0
OUTPUT=""
RESULT=0

# Runs a command and keeps its output and its exit status for the checks that follow.
run() { OUTPUT="$("$@" 2>&1 < /dev/null)"; RESULT=$?; }
run_in() { local folder="$1"; shift; OUTPUT="$(cd "$folder" && "$@" 2>&1 < /dev/null)"; RESULT=$?; }

# Checks that a command succeeds.
check() {
    local name="$1"
    shift
    CHECKS=$((CHECKS + 1))
    "$@" > /dev/null 2>&1 && return 0
    FAILED=$((FAILED + 1))
    echo "✗ $name"
    sed 's/^/    /' <<< "$OUTPUT"
}

not() { ! "$@"; }
succeeds() { [[ $RESULT -eq 0 ]]; }
fails() { [[ $RESULT -ne 0 ]]; }
# Whether the output contains every one of the texts, or none of them.
has() { local text; for text in "$@"; do grep -qF -- "$text" <<< "$OUTPUT" || return 1; done; }
lacks() { local text; for text in "$@"; do ! grep -qF -- "$text" <<< "$OUTPUT" || return 1; done; }
changed_nothing() { ! grep -q '^ *[+-] ' <<< "$OUTPUT"; }
links_to() { [[ "$(readlink "$1")" == "$2" ]]; }
is_clean() { [[ -z "$(git -C "$1" status --short)" ]]; }
json() { jq -e "$2" "$1"; }

# Prints the result of the test, as its last command.
finish() {
    echo "$((CHECKS - FAILED)) of $CHECKS checks passed."
    [[ $FAILED -eq 0 ]]
}

# MARK: - Fixture

commit_all() { git -C "$1" add -A && git -C "$1" commit -q --allow-empty -m "$2"; }

create_repository() {
    git init -q -b main "$1"
    cp "$2" "$1/AGENTS.md"
    commit_all "$1" "Start"
}

# Ends the test if a step fails, since the checks would run against an incomplete workspace.
create_fixture() {
    # Not in a condition, such as `|| exit`, since that turns off `set -e` inside.
    (set -e; build_fixture)
    if [[ $? -ne 0 ]]; then
        echo "✗ The workspace of the test could not be created." >&2
        exit 1
    fi
}

build_fixture() {
    mkdir -p "$HOME/.claude" "$WORKSPACE"
    git clone -q "$SOURCE" "$SNAP"
    git -C "$SNAP" checkout -q -B main
    git -C "$SOURCE" diff --binary HEAD > "$ROOT/uncommitted.patch"
    if [[ -s "$ROOT/uncommitted.patch" ]]; then git -C "$SNAP" apply "$ROOT/uncommitted.patch"; fi
    git -C "$SOURCE" ls-files -z --others --exclude-standard > "$ROOT/new-files"
    tar -C "$SOURCE" --null -T "$ROOT/new-files" -cf "$ROOT/new-files.tar"
    tar -C "$SNAP" -xf "$ROOT/new-files.tar"
    # Only the packages of the fixture, with a remote that a test creates where it needs one.
    mkdir "$REMOTES"
    jq -n --arg remotes "$REMOTES" '{packages: [{url: "\($remotes)/snap-core"}, {url: "\($remotes)/snap-style"}]}' > "$SNAP/packages.json"
    commit_all "$SNAP" "Uncommitted changes"
    # So nothing a test does can reach the checkout it was cloned from.
    git -C "$SNAP" remote remove origin

    create_repository "$CORE" "$SNAP/package-template/AGENTS.md"
    create_repository "$STYLE" "$SNAP/package-template/AGENTS.md"
    echo "# Project" > "$ROOT/project.md"
    create_repository "$WORKSPACE/project" "$ROOT/project.md"
    create_repository "$WORKSPACE/not-enabled" "$ROOT/project.md"
}

# Writes the entry of snap-core in ~/.claude.json.
write_approval() { jq -n --arg folder "$CORE" "{other: 1, projects: {(\$folder): $1}}" > "$CLAUDE_JSON"; }
