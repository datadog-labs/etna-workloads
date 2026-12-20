# nextest cargo-nextest-0.9.154 workload

11 historical bugs in [nextest](https://github.com/nextest-rs/nextest), each re-injected into **nextest cargo-nextest-0.9.154**
(git 9849ad241920) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 11 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on cargo-nextest-0.9.154
  - adapted: re-expressed on cargo-nextest-0.9.154 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 11
- Symptoms: 9 wrong_result, 1 panic, 1 error_handling
- Caught by one of nextest's own property tests (up to 100000 cases): 0 of 11

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean cargo-nextest-0.9.154 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/nextest                 # cargo-nextest-0.9.154 + the Marauders variants + Cargo.lock
    cd /tmp/nextest
    marauders set --path . --variant nextest_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/nextest       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/nextest out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant nextest_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/nextest_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/nextest-rs/nextest.
