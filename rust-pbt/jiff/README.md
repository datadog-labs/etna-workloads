# jiff 1.1.1 workload

31 historical bugs in [jiff](https://github.com/burntsushi/jiff), each re-injected into **jiff 1.1.1**
(git eaac039b8afb) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 29 verbatim, 2 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on 1.1.1
  - adapted: re-expressed on 1.1.1 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 31
- Symptoms: 22 wrong_result, 6 panic, 2 hang, 1 error_handling
- Caught by one of jiff's own property tests (up to 100000 cases): 0 of 31

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean 1.1.1 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/jiff                 # 1.1.1 + the Marauders variants + Cargo.lock
    cd /tmp/jiff
    marauders set --path . --variant jiff_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/jiff       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/jiff out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant jiff_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/jiff_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/burntsushi/jiff.
