# librustzcash zcash_client_sqlite-0.24.0 workload

2 historical bugs in [librustzcash](https://github.com/zcash/librustzcash), each re-injected into **librustzcash zcash_client_sqlite-0.24.0**
(git 799b3a02eff5) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 2 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on zcash_client_sqlite-0.24.0
  - adapted: re-expressed on zcash_client_sqlite-0.24.0 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 2
- Symptoms: 1 panic, 1 wrong_result
- Caught by one of librustzcash's own property tests (up to 100000 cases): 0 of 2

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean zcash_client_sqlite-0.24.0 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/librustzcash                 # zcash_client_sqlite-0.24.0 + the Marauders variants + Cargo.lock
    cd /tmp/librustzcash
    marauders set --path . --variant librustzcash_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/librustzcash       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/librustzcash out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant librustzcash_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/librustzcash_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/zcash/librustzcash.
