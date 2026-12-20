# quick-junit quick-junit-0.9.0 workload

1 historical bugs in [quick-junit](https://github.com/nextest-rs/quick-junit), each re-injected into **quick-junit quick-junit-0.9.0**
(git 85daa57d7e3d) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 1 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on quick-junit-0.9.0
  - adapted: re-expressed on quick-junit-0.9.0 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 1
- Symptoms: 1 error_handling
- Caught by one of quick-junit's own property tests (up to 100000 cases): 0 of 1

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean quick-junit-0.9.0 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/quick-junit                 # quick-junit-0.9.0 + the Marauders variants + Cargo.lock
    cd /tmp/quick-junit
    marauders set --path . --variant quick_junit_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/quick-junit       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/quick-junit out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant quick_junit_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/quick_junit_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/nextest-rs/quick-junit.
