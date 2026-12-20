# flate2 v1.1.11 workload

6 historical bugs in [flate2](https://github.com/rust-lang/flate2-rs), each re-injected into **flate2 v1.1.11**
(git cd06529164c5) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 5 verbatim, 1 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on v1.1.11
  - adapted: re-expressed on v1.1.11 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2023: 2, 2026: 4
- Symptoms: 2 panic, 2 wrong_result, 1 error_handling, 1 hang
- Caught by one of flate2's own property tests (up to 100000 cases): 0 of 6

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean v1.1.11 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/flate2                 # v1.1.11 + the Marauders variants + Cargo.lock
    cd /tmp/flate2
    marauders set --path . --variant flate2_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/flate2       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/flate2 out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant flate2_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/flate2_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/rust-lang/flate2-rs.
