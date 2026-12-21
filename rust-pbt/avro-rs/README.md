# avro-rs rel/release-0.23.0 workload

12 historical bugs in [avro-rs](https://github.com/apache/avro-rs), each re-injected into **avro-rs rel/release-0.23.0**
(git a4e9e99f9109) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 8 verbatim, 4 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on rel/release-0.23.0
  - adapted: re-expressed on rel/release-0.23.0 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2022: 1, 2026: 11
- Symptoms: 5 wrong_result, 4 error_handling, 1 panic, 1 hang, 1 crash_or_ub
- Caught by one of avro-rs's own property tests (up to 100000 cases): 0 of 12

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean rel/release-0.23.0 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/avro-rs                 # rel/release-0.23.0 + the Marauders variants + Cargo.lock
    cd /tmp/avro-rs
    marauders set --path . --variant avro_rs_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/avro-rs       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/avro-rs out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant avro_rs_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/avro_rs_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/apache/avro-rs.
