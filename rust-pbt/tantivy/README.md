# tantivy 0.27.0 workload

30 historical bugs in [tantivy](https://github.com/quickwit-oss/tantivy), each re-injected into **tantivy 0.27.0**
(git 67889269cae6) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 23 verbatim, 7 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on 0.27.0
  - adapted: re-expressed on 0.27.0 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2020: 2, 2021: 1, 2022: 2, 2023: 3, 2024: 7, 2025: 4, 2026: 11
- Symptoms: 24 wrong_result, 4 error_handling, 2 panic
- Caught by one of tantivy's own property tests (up to 100000 cases): 3 of 30 (configured counts of the catching properties: 32, 50, 256)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean 0.27.0 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/tantivy                 # 0.27.0 + the Marauders variants + Cargo.lock
    cd /tmp/tantivy
    marauders set --path . --variant tantivy_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/tantivy       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/tantivy out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant tantivy_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/tantivy_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/quickwit-oss/tantivy.
