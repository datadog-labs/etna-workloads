#!/bin/bash
# Make a Marauders project out of tar-core etna-base and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant tar_core_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet https://github.com/composefs/tar-core.git "$dest"
git -C "$dest" checkout --quiet 6d27e1366d98a2a1b81171054500439954a6e9a1
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "tar-core etna-base with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
