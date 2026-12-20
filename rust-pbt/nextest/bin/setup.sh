#!/bin/bash
# Make a Marauders project out of nextest cargo-nextest-0.9.154 and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant nextest_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet --depth 1 --branch cargo-nextest-0.9.154 https://github.com/nextest-rs/nextest.git "$dest"
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "nextest cargo-nextest-0.9.154 with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
