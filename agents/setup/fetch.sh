#!/usr/bin/env bash
set -uo pipefail

# Fetches a repository with a timeout, so an unreachable remote does not hold up the start of a session. Never pulls.
# Run by status-project.sh and status-suite.sh.
# Usage: fetch.sh <repository>
# Prints nothing, and exits with 1 if the fetch failed or took too long.

[[ $# -eq 1 ]] || { echo "Usage: $(basename "$0") <repository>" >&2; exit 2; }

TIMEOUT_SECONDS=10

# macOS has no `timeout`. Ends git with TERM, on which it removes its locks and ends the process of its connection.
export GIT_TERMINAL_PROMPT=0
perl -e '
    my $timeout = shift;
    my $git = fork // exit 1;
    if (!$git) { exec @ARGV or exit 1 }
    $SIG{ALRM} = sub { kill TERM => $git };
    alarm $timeout;
    waitpid $git, 0;
    exit($? ? 1 : 0);
' "$TIMEOUT_SECONDS" git -C "$1" fetch --quiet --prune > /dev/null 2>&1
