# wincode wincode@v0.6.3 workload

7 historical bugs in [wincode](https://github.com/anza-xyz/wincode), each re-injected into **wincode wincode@v0.6.3**
(git 06f83afe23d1) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 6 verbatim, 1 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on wincode@v0.6.3
  - adapted: re-expressed on wincode@v0.6.3 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 7
- Symptoms: 4 error_handling, 2 crash_or_ub, 1 other
- Caught by one of wincode's own property tests (up to 100000 cases): 0 of 7

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean wincode@v0.6.3 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/wincode                 # wincode@v0.6.3 + the Marauders variants + Cargo.lock
    cd /tmp/wincode
    marauders set --path . --variant wincode_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/wincode       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/wincode out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant wincode_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/wincode_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/anza-xyz/wincode.
