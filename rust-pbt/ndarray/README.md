# ndarray 0.17.2 workload

2 historical bugs in [ndarray](https://github.com/rust-ndarray/ndarray), each re-injected into **ndarray 0.17.2**
(git 2cf23d6abf5f) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 2 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on 0.17.2
  - adapted: re-expressed on 0.17.2 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2019: 1, 2024: 1
- Symptoms: 1 wrong_result, 1 crash_or_ub
- Caught by one of ndarray's own property tests (up to 100000 cases): 0 of 2

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean 0.17.2 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/ndarray                 # 0.17.2 + the Marauders variants + Cargo.lock
    cd /tmp/ndarray
    marauders set --path . --variant ndarray_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/ndarray       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/ndarray out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant ndarray_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests -p ndarray`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/ndarray_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/rust-ndarray/ndarray.
