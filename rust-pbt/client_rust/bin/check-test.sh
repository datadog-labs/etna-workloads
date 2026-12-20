#!/bin/bash
# Run a bug's oracle tests (the upstream tests its fix added) in TREE.
# Exit 1 when an oracle test fails (bug observed), 0 when all pass.
#   bin/check-test.sh <bug-id> <tree>
set -u
here="$(cd "$(dirname "$0")/.." && pwd)"
tree="$(cd "$2" && pwd)"
names=$(python3 -c 'import json,sys; print(" ".join(t.rsplit("::",1)[-1] for t in json.load(open(sys.argv[1]))["tests"]))' "$here/bugs/$1/oracle.json")
out=$(cd "$tree/" && cargo test --tests -p prometheus-client --all-features --no-fail-fast -- $names 2>&1)
echo "$out" | grep -E '^test .* \.\.\. (ok|FAILED)$'
echo "$out" | grep -qE '^test .* \.\.\. FAILED$' && exit 1
exit 0
