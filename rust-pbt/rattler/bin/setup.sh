#!/bin/bash
# Make a Marauders project out of rattler rattler_git-v0.4.5 and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant rattler_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet --depth 1 --branch rattler_git-v0.4.5 https://github.com/conda/rattler.git "$dest"
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "rattler rattler_git-v0.4.5 with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
