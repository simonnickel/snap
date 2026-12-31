#!/usr/bin/env bash
set -euo pipefail

# Prints the folder of each repository of the suite in a workspace folder, one per line. A repository belongs to the suite
# if its AGENTS.md imports the suite layer, also one that is no package. It changes nothing.
# Run by setup-suite.sh and status-suite.sh.
# Usage: suite-repositories.sh <workspace>

for agents in "$1"/*/AGENTS.md; do
    if grep -q '^@\.snap/AGENTS-suite\.md' "$agents"; then dirname "$agents"; fi
done
