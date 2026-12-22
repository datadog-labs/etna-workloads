#!/bin/bash
# Make a Marauders project out of frost frost-core/v3.0.0 and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant frost_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet --depth 1 --branch frost-core/v3.0.0 https://github.com/zcashfoundation/frost.git "$dest"
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "frost frost-core/v3.0.0 with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
