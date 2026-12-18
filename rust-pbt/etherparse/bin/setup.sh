#!/bin/bash
# Make a Marauders project out of etherparse v0.21.1 and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant etherparse_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet --depth 1 --branch v0.21.1 https://github.com/JulianSchmid/etherparse.git "$dest"
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "etherparse v0.21.1 with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
