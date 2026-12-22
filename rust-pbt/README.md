# rust-pbt: historical bugs in Rust crates with property-based tests

79 workloads, one per Rust crate, with **468 strict historical bugs** re-injected
into a pinned release of each crate. They come from a study of whether the case
counts that Rust projects give their property-based tests (proptest's default
256, quickcheck's 100, or a count set in code or CI) are high enough to catch
real bugs. Each bug carries, besides the usual injection and oracle, a
measurement of how the crate's **own** property tests detect it.

| Workload | Release | Upstream license | Bugs | verbatim / adapted | caught by the crate's properties |
|---|---|---|---|---|---|
| [`asserting/`](asserting) | v0.18.0 | MIT OR Apache-2.0 | 3 | 3 / 0 | 0 |
| [`atoi/`](atoi) | v3.1.1 | MIT | 1 | 1 / 0 | 0 |
| [`avro-rs/`](avro-rs) | rel/release-0.23.0 | Apache-2.0 | 12 | 8 / 4 | 0 |
| [`bao-tree/`](bao-tree) | v0.17.0 | MIT OR Apache-2.0 | 3 | 2 / 1 | 1 |
| [`bincode/`](bincode) | v3.2.1 | MIT OR Apache-2.0 | 5 | 4 / 1 | 1 |
| [`capnproto-rust/`](capnproto-rust) | capnpc-v0.28.5 | MIT | 11 | 9 / 2 | 0 |
| [`charabia/`](charabia) | v0.10.0 | MIT | 2 | 2 / 0 | 0 |
| [`client_rust/`](client_rust) | v0.26.0 | Apache-2.0 OR MIT | 1 | 1 / 0 | 0 |
| [`codspeed-rust/`](codspeed-rust) | v6.2.0 | Apache-2.0 OR MIT | 1 | 1 / 0 | 0 |
| [`compact_str/`](compact_str) | v0.10.0 | MIT | 2 | 1 / 1 | 0 |
| [`crypto-bigint/`](crypto-bigint) | v0.7.12 | Apache-2.0 OR MIT | 15 | 15 / 0 | 1 |
| [`datafusion-functions-json/`](datafusion-functions-json) | v0.56.0 | Apache-2.0 | 13 | 3 / 10 | 7 |
| [`discv5/`](discv5) | v0.12.0 | Apache-2.0 | 8 | 6 / 2 | 2 |
| [`edit-distance/`](edit-distance) | 2.2.2 | Apache-2.0 | 1 | 0 / 1 | 1 |
| [`etherparse/`](etherparse) | v0.21.1 | MIT OR Apache-2.0 | 2 | 1 / 1 | 2 |
| [`flate2/`](flate2) | v1.1.11 | MIT OR Apache-2.0 | 6 | 5 / 1 | 0 |
| [`frost/`](frost) | frost-core/v3.0.0 | MIT OR Apache-2.0 | 2 | 2 / 0 | 0 |
| [`future-queue/`](future-queue) | 0.4.1 | MIT OR Apache-2.0 | 1 | 1 / 0 | 0 |
| [`guppy/`](guppy) | target-spec-3.8.0 | MIT OR Apache-2.0 | 8 | 8 / 0 | 0 |
| [`hannoy/`](hannoy) | v0.3.0 | MIT | 1 | 1 / 0 | 0 |
| [`highway-rs/`](highway-rs) | v1.3.0 | MIT | 1 | 1 / 0 | 0 |
| [`ic-stable-structures/`](ic-stable-structures) | v0.7.2 | Apache-2.0 | 2 | 2 / 0 | 0 |
| [`incrementalmerkletree/`](incrementalmerkletree) | shardtree-v0.8.2 | MIT OR Apache-2.0 | 2 | 1 / 1 | 0 |
| [`iroh/`](iroh) | v1.7.0 | Apache-2.0 OR MIT | 19 | 19 / 0 | 0 |
| [`iroh-blobs/`](iroh-blobs) | v0.105.0 | MIT OR Apache-2.0 | 10 | 10 / 0 | 0 |
| [`jiff/`](jiff) | 1.1.1 | Unlicense OR MIT | 31 | 29 / 2 | 0 |
| [`jsonb/`](jsonb) | v0.6.0 | Apache-2.0 | 2 | 0 / 2 | 0 |
| [`kurbo/`](kurbo) | v0.13.2 | MIT OR Apache-2.0 | 5 | 5 / 0 | 0 |
| [`leb128/`](leb128) | 0.2.7 | MIT OR Apache-2.0 | 1 | 1 / 0 | 1 |
| [`lexpr/`](lexpr) | serde-lexpr/v0.1.3 | MIT OR Apache-2.0 | 4 | 2 / 2 | 0 |
| [`libp2p/`](libp2p) | libp2p-identity-v0.3.1 | MIT | 8 | 8 / 0 | 0 |
| [`librustzcash/`](librustzcash) | zcash_client_sqlite-0.24.0 | MIT OR Apache-2.0 | 2 | 2 / 0 | 0 |
| [`libsystemd-rs/`](libsystemd-rs) | v0.7.2 | MIT OR Apache-2.0 | 1 | 1 / 0 | 0 |
| [`matrixcompare/`](matrixcompare) | v0.3.0 | MIT | 1 | 1 / 0 | 0 |
| [`metrics/`](metrics) | metrics-v0.25.1 | MIT | 3 | 3 / 0 | 0 |
| [`monero-rs/`](monero-rs) | v0.22.1 | MIT | 1 | 1 / 0 | 1 |
| [`nalgebra/`](nalgebra) | v0.35.0 | Apache-2.0 | 5 | 5 / 0 | 1 |
| [`ndarray/`](ndarray) | 0.17.2 | MIT OR Apache-2.0 | 2 | 2 / 0 | 0 |
| [`nextest/`](nextest) | cargo-nextest-0.9.154 | MIT OR Apache-2.0 | 11 | 11 / 0 | 0 |
| [`noq/`](noq) | noq-proto-v1.7.0 | MIT OR Apache-2.0 | 22 | 22 / 0 | 0 |
| [`orc-rust/`](orc-rust) | v0.9.0 | Apache-2.0 | 7 | 7 / 0 | 0 |
| [`orchard/`](orchard) | 0.17.0 | MIT OR Apache-2.0 | 3 | 3 / 0 | 1 |
| [`orion/`](orion) | 0.18.1 | MIT | 4 | 4 / 0 | 0 |
| [`pilota/`](pilota) | pilota-0.12.3 | MIT OR Apache-2.0 | 3 | 2 / 1 | 0 |
| [`quick-junit/`](quick-junit) | quick-junit-0.9.0 | Apache-2.0 OR MIT | 1 | 0 / 1 | 0 |
| [`quickcheck/`](quickcheck) | 1.1.0 | Unlicense OR MIT | 1 | 1 / 0 | 0 |
| [`radix_trie/`](radix_trie) | v0.3.1 | MIT | 1 | 0 / 1 | 0 |
| [`rangemap/`](rangemap) | v1.9.0 | MIT OR Apache-2.0 | 1 | 1 / 0 | 0 |
| [`rattler/`](rattler) | rattler_git-v0.4.5 | BSD-3-Clause | 3 | 3 / 0 | 0 |
| [`rawzip/`](rawzip) | v0.5.3 | MIT | 11 | 9 / 2 | 1 |
| [`re_arrow2/`](re_arrow2) | commit 2f53aece5898 | Apache-2.0 | 7 | 7 / 0 | 0 |
| [`redis-rs/`](redis-rs) | redis-1.8.0 | BSD-3-Clause | 8 | 8 / 0 | 0 |
| [`reth-core/`](reth-core) | v0.9.0 | MIT OR Apache-2.0 | 2 | 2 / 0 | 0 |
| [`roaring/`](roaring) | v0.12.0 | MIT OR Apache-2.0 | 10 | 9 / 1 | 1 |
| [`rpgp/`](rpgp) | v0.23.0 | MIT OR Apache-2.0 | 12 | 12 / 0 | 1 |
| [`rust-server-sdk-evaluation/`](rust-server-sdk-evaluation) | 2.3.1 | Apache-2.0 | 2 | 2 / 0 | 0 |
| [`rustcrypto-elliptic-curves/`](rustcrypto-elliptic-curves) | p521/v0.14.1 | Apache-2.0 OR MIT | 6 | 6 / 0 | 0 |
| [`rustcrypto-formats/`](rustcrypto-formats) | x509-cert/v0.3.2 | Apache-2.0 OR MIT | 34 | 27 / 7 | 4 |
| [`rustcrypto-utils/`](rustcrypto-utils) | block-buffer-v0.12.3 | Apache-2.0 OR MIT | 1 | 1 / 0 | 0 |
| [`rustfst/`](rustfst) | rustfst-v1.3.1 | MIT OR Apache-2.0 | 1 | 1 / 0 | 1 |
| [`rustworkx/`](rustworkx) | 0.18.0 | Apache-2.0 | 1 | 1 / 0 | 0 |
| [`rusty_money/`](rusty_money) | v0.5.1 | MIT | 5 | 4 / 1 | 2 |
| [`rv/`](rv) | v0.20.2 | MIT | 3 | 2 / 1 | 0 |
| [`s2n-quic/`](s2n-quic) | v1.93.0 | Apache-2.0 | 11 | 11 / 0 | 0 |
| [`simd-json/`](simd-json) | v0.19.0 | Apache-2.0 OR MIT | 10 | 10 / 0 | 0 |
| [`slatedb/`](slatedb) | bindings/go/v0.18.1 | Apache-2.0 | 16 | 16 / 0 | 1 |
| [`sonora/`](sonora) | sonora-aec3-v0.3.0 | BSD-3-Clause | 5 | 5 / 0 | 0 |
| [`sspi-rs/`](sspi-rs) | v2026.12.15.0 | MIT OR Apache-2.0 | 6 | 6 / 0 | 0 |
| [`tailscale-rs/`](tailscale-rs) | v0.7.1 | BSD-3-Clause | 1 | 1 / 0 | 0 |
| [`tantivy/`](tantivy) | 0.27.0 | MIT | 30 | 23 / 7 | 3 |
| [`tar-core/`](tar-core) | commit 6d27e1366d98 | MIT OR Apache-2.0 | 5 | 4 / 1 | 1 |
| [`time/`](time) | v0.3.55 | MIT OR Apache-2.0 | 1 | 1 / 0 | 0 |
| [`uom/`](uom) | v0.38.0 | Apache-2.0 OR MIT | 1 | 1 / 0 | 1 |
| [`vt100/`](vt100) | v0.18.1 | MIT | 4 | 0 / 4 | 0 |
| [`weak-table-rs/`](weak-table-rs) | v0.4.0 | MIT | 1 | 1 / 0 | 0 |
| [`wincode/`](wincode) | wincode@v0.6.3 | Apache-2.0 | 7 | 6 / 1 | 0 |
| [`wl-clipboard-rs/`](wl-clipboard-rs) | v0.9.5 | MIT OR Apache-2.0 | 1 | 1 / 0 | 0 |
| [`zlib-rs/`](zlib-rs) | v0.6.10 | Zlib | 9 | 7 / 2 | 0 |
| [`zrip/`](zrip) | v0.8.1 | MIT | 2 | 0 / 2 | 0 |

Each workload directory follows the layout of the other etna-workloads
(injection patches that are also [Marauders](https://github.com/alpaylan/marauders)
patch variants, `meta.json`, `oracle.json`, `bin/` scripts, its own `LICENSE`,
`NOTICE` and `LICENSE-3rdparty.csv`), plus `pbt.json` per bug and the
`Cargo.lock` every result was produced with. `tool/` is the pipeline.

## How bugs were found and verified

1. **Mine.** Every non-merge commit reachable from the release whose subject is
   fix-like, or that changes both implementation and test code, is a candidate.
   Its diff is split into implementation hunks and test hunks (test files and
   `#[cfg(test)]`/`#[test]`/`proptest!` regions); the tests it adds or changes
   are the oracle.
2. **Inject.** Verbatim: the implementation hunks reversed on the release
   (`git apply -R`, then with reduced context, then 3-way). Adapted: where they
   no longer apply, a Claude agent (Sonnet, sandboxed, no network) re-expresses
   the bug on the release and maps each hunk to the fix in `RATIONALE.md`.
   Adapted candidates were limited to fixes that touch functions the crate's
   property tests execute (`cargo llvm-cov` over the property tests only).
3. **Triage.** A Claude agent (Sonnet) labels each fix (bug, feature, refactor,
   performance, build, test, docs) and its symptom; only `bug` is kept.
4. **Strict gate.** With the injection, an oracle test fails; on the clean
   release it passes. Confirmed by a second independent run of the oracle tests
   on clean and injected trees.
5. **Anchor (adapted only).** At the original fix commit, reversing the fix's
   implementation hunks makes the same oracle tests fail
   (`signature_equivalence: exact` in meta.json). Adapted bugs whose anchor
   could not be shown (old commits that no longer build, or the fix's tests
   needing API the fix added) are not included.

## The property-test measurement (`pbt.json`)

Every proptest and quickcheck property of the crate is run with an
"etna-mode" copy of the framework (`tool/runner_patch.py`, swapped in with
`[patch.crates-io]`; properties and their strategies are untouched). For each
property run it ignores the configured count, runs up to 100000 cases or 10 s,
does not stop at the first failure (no shrinking), seeds deterministically,
and records the configured count, cases run and failing cases. A property
counts as catching a bug when its failure rate with the injection is above its
rate on the clean release (two clean seeds; one-sided Poisson test, α = 1e-3).
The chance one run of n cases catches the bug is 1 − (1 − p)ⁿ per property,
combined over the catching properties. Builds for the measurement use
`opt-level = 2` with debug assertions and overflow checks kept on.

## What the study found

Over all 1514 measured injections that triage labels a bug (strict or not,
across every crate measured so far; the ones here are the strict, confirmed
subset). A sweep over every crate on crates.io with at least 100k downloads, a
release since 2025 and at least five property-test entry points is in
progress; these numbers will move as it completes.

- **Reach dominates.** 1386 of 1514 (92%) are not caught by any of the crate's
  own properties even at 100000 cases. More cases would not help them.
- **Counts matter for a minority.** Of the 128 that some property catches,
  112 are caught reliably (≥ 95% per suite run) at the configured counts and 16
  are not. Of these, the six from the first batch, pooled over five seeds,
  the per-run chance at the configured count is 4%, 23%, 27%, 60%, 69% and 73%
  (at 1000 cases per property: 14%, 65%, 70%, 100%, 100% and 99%); the two
  from the second batch (one seed) are 63% and 65% (98% at 1000 cases).
- Mean chance that one suite run catches a property-catchable bug:

  | cases per property | 10 | 100 | 256 | 1000 | 10000 | as configured |
  |---|---|---|---|---|---|---|
  | chance | 0.80 | 0.92 | 0.95 | 0.98 | 1.00 | 0.93 |

Caveats: candidates were prioritised by property-test reach, so the share of
reachable bugs is likely higher here than over a crate's whole fix history;
the labels of non-strict bugs rest on triage alone; one seed per bug (five
for the six bugs above).

## Use

    tantivy/bin/setup.sh /tmp/tantivy               # release + Marauders variants + Cargo.lock
    cd /tmp/tantivy && marauders set --path . --variant tantivy_<id>
    tantivy/bin/check-test.sh <id> /tmp/tantivy     # 1 = an oracle test fails
    tantivy/bin/check-pbt.sh /tmp/tantivy out.jsonl # per-property failure rates
    marauders unset --path . --variant tantivy_<id>

Builds use stable Rust 1.100.
