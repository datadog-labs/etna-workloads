#!/bin/bash
# Apply a bug's injection to an unmodified metrics metrics-v0.25.1 tree.
#   bin/apply.sh <bug-id> <tree> [-R]   (-R removes it again)
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
patch -p1 --batch ${3:-} -d "$2" < "$here/bugs/$1/injection.patch"
