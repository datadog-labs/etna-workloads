#!/bin/bash
# Build etna-mode copies of the proptest / quickcheck 1.x versions a Cargo.lock uses
# and print the path of a cargo --config file that patches them in.
#   runner-config.sh <Cargo.lock> [cache-dir]
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
lock="$1"; cache="${2:-${XDG_CACHE_HOME:-$HOME/.cache}/etna-pbt-runners}"
mkdir -p "$cache/orig"
cfg="$cache/patch-$(sha1sum "$lock" | cut -c1-12).toml"
echo "[patch.crates-io]" > "$cfg"
python3 - "$lock" <<'PY' | while read crate ver; do
import re, sys
seen = set()
for c, v in re.findall(r'name = "(proptest|quickcheck)"\nversion = "([^"]+)"', open(sys.argv[1]).read()):
    if v.startswith("1.") and c not in seen:
        seen.add(c); print(c, v)
PY
  o="$cache/orig/$crate-$ver"
  [ -d "$o" ] || curl -sfL "https://static.crates.io/crates/$crate/$crate-$ver.crate" | tar xz -C "$cache/orig"
  [ -d "$cache/$crate-$ver" ] || python3 "$here/runner_patch.py" "$o" "$cache/$crate-$ver" >/dev/null
  echo "$crate = { path = \"$cache/$crate-$ver\" }" >> "$cfg"
done
echo "$cfg"
