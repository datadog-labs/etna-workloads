#!/bin/bash
# Make a Marauders project out of noq noq-proto-v1.7.0 and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant noq_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet --depth 1 --branch noq-proto-v1.7.0 https://github.com/n0-computer/noq.git "$dest"
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "noq noq-proto-v1.7.0 with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
