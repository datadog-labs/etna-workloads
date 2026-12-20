#!/bin/bash
# Measure every property test in TREE with the etna-mode runner (see ../tool/README.md):
# per property, the configured case count and the failure rate over up to 100000 cases.
#   bin/check-pbt.sh <tree> <out.jsonl> [seed]
set -eu
here="$(cd "$(dirname "$0")/.." && pwd)"
tree="$(cd "$1" && pwd)"; out="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
patch=$("$here/../tool/runner-config.sh" "$tree/Cargo.lock")
cd "$tree/"
ETNA_PBT_LOG="$out" ETNA_PBT_CASES=100000 ETNA_PBT_TIME_MS=10000 ETNA_PBT_SEED=${3:-0} \
  CARGO_PROFILE_DEV_OPT_LEVEL=2 CARGO_PROFILE_TEST_OPT_LEVEL=2 \
  cargo test --tests --config "$patch" -p prometheus-client --all-features --no-fail-fast >/dev/null 2>&1 || true
echo "$(wc -l < "$out") property runs in $out"
