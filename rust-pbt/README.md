# rust-pbt: historical bugs in Rust crates with property-based tests

Ten workloads, one per Rust crate, with **66 strict historical bugs** re-injected
into a pinned release of each crate. They come from a study of whether the case
counts that Rust projects give their property-based tests (proptest's default
256, quickcheck's 100, or a count set in code or CI) are high enough to catch
real bugs. Each bug carries, besides the usual injection and oracle, a
measurement of how the crate's **own** property tests detect it.

| Workload | Release | Upstream license | Bugs | verbatim / adapted | caught by the crate's properties |
|---|---|---|---|---|---|
| [`compact_str/`](compact_str) | v0.10.0 | MIT | 2 | 1 / 1 | 0 |
| [`etherparse/`](etherparse) | v0.21.1 | MIT OR Apache-2.0 | 2 | 1 / 1 | 2 |
| [`ic-stable-structures/`](ic-stable-structures) | v0.7.2 | Apache-2.0 | 2 | 2 / 0 | 0 |
| [`nalgebra/`](nalgebra) | v0.35.0 | Apache-2.0 | 5 | 5 / 0 | 1 |
| [`rangemap/`](rangemap) | v1.9.0 | MIT OR Apache-2.0 | 1 | 1 / 0 | 0 |
| [`roaring/`](roaring) | v0.12.0 | MIT OR Apache-2.0 | 10 | 9 / 1 | 1 |
| [`tantivy/`](tantivy) | 0.27.0 | MIT | 30 | 23 / 7 | 3 |
| [`time/`](time) | v0.3.55 | MIT OR Apache-2.0 | 1 | 1 / 0 | 0 |
| [`vt100/`](vt100) | v0.18.1 | MIT | 4 | 0 / 4 | 0 |
| [`zlib-rs/`](zlib-rs) | v0.6.10 | Zlib | 9 | 7 / 2 | 0 |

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

Over all 237 measured injections that triage labels a bug (strict or not, 12
crates; the 66 here are the strict, confirmed subset):

- **Reach dominates.** 185 of 237 (78%) are not caught by any of the crate's
  own properties even at 100000 cases. More cases would not help them.
- **Counts matter for a minority.** Of the 52 that some property catches,
  46 are caught reliably (≥ 95% per suite run) at the configured counts and 6
  are not. Pooled over five seeds, their per-run chance at the configured
  count is 4%, 23%, 27%, 60%, 69% and 73%; at 1000 cases per property it
  would be 14%, 65%, 70%, 100%, 100% and 99%.
- Mean chance that one suite run catches a property-catchable bug:

  | cases per property | 10 | 100 | 256 | 1000 | 10000 | as configured |
  |---|---|---|---|---|---|---|
  | chance | 0.84 | 0.93 | 0.95 | 0.97 | 0.99 | 0.93 |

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
