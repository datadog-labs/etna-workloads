# rawzip v0.5.3 workload

11 historical bugs in [rawzip](https://github.com/nickbabcock/rawzip), each re-injected into **rawzip v0.5.3**
(git 33cab5aff0bf) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 9 verbatim, 2 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on v0.5.3
  - adapted: re-expressed on v0.5.3 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2025: 1, 2026: 10
- Symptoms: 6 wrong_result, 2 panic, 2 error_handling, 1 other
- Caught by one of rawzip's own property tests (up to 100000 cases): 1 of 11 (configured counts of the catching properties: 100)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean v0.5.3 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/rawzip                 # v0.5.3 + the Marauders variants + Cargo.lock
    cd /tmp/rawzip
    marauders set --path . --variant rawzip_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/rawzip       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/rawzip out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant rawzip_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/rawzip_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/nickbabcock/rawzip.
