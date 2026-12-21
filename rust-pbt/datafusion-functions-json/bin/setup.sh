#!/bin/bash
# Make a Marauders project out of datafusion-functions-json v0.56.0 and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant datafusion_functions_json_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet --depth 1 --branch v0.56.0 https://github.com/datafusion-contrib/datafusion-functions-json.git "$dest"
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "datafusion-functions-json v0.56.0 with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
