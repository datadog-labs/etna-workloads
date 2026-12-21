#!/bin/bash
# Make a Marauders project out of rust-server-sdk-evaluation 2.3.1 and this workload's bugs.
#   bin/setup.sh <dest>
# Then: marauders list|set|unset --path <dest> [--variant rust_server_sdk_evaluation_<id>]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
dest="${1:?usage: bin/setup.sh <dest>}"
if [ -e "$dest" ]; then echo "$dest already exists" >&2; exit 1; fi
git clone --quiet --depth 1 --branch 2.3.1 https://github.com/launchdarkly/rust-server-sdk-evaluation.git "$dest"
cp "$here/Cargo.lock" "$dest/Cargo.lock"   # the lockfile every result was produced with
cp -R "$here/patches" "$dest/patches"
cp "$here/marauder.toml" "$dest/marauder.toml"
echo "rust-server-sdk-evaluation 2.3.1 with $(ls "$dest/patches" | wc -l | tr -d ' ') bug variants in $dest"
