#!/bin/bash
# Make a Marauders project out of re_arrow2 etna-base and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant re_arrow2_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet https://github.com/rerun-io/re_arrow2.git "$dest"
git -C "$dest" checkout --quiet 2f53aece5898ce100b83d1434d846d7008fccdfe
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "re_arrow2 etna-base with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
