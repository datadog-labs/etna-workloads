# slatedb bindings/go/v0.18.1 workload

16 historical bugs in [slatedb](https://github.com/slatedb/slatedb), each re-injected into **slatedb bindings/go/v0.18.1**
(git 7351512d7324) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 16 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on bindings/go/v0.18.1
  - adapted: re-expressed on bindings/go/v0.18.1 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 16
- Symptoms: 10 wrong_result, 4 error_handling, 2 panic
- Caught by one of slatedb's own property tests (up to 100000 cases): 1 of 16 (configured counts of the catching properties: 256)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean bindings/go/v0.18.1 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/slatedb                 # bindings/go/v0.18.1 + the Marauders variants + Cargo.lock
    cd /tmp/slatedb
    marauders set --path . --variant slatedb_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/slatedb       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/slatedb out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant slatedb_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/slatedb_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/slatedb/slatedb.
