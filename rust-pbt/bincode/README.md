# bincode v3.2.1 workload

5 historical bugs in [bincode](https://github.com/apich-organization/bincode), each re-injected into **bincode v3.2.1**
(git 640146786867) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 4 verbatim, 1 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on v3.2.1
  - adapted: re-expressed on v3.2.1 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 5
- Symptoms: 4 wrong_result, 1 crash_or_ub
- Caught by one of bincode's own property tests (up to 100000 cases): 1 of 5 (configured counts of the catching properties: 1000)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean v3.2.1 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/bincode                 # v3.2.1 + the Marauders variants + Cargo.lock
    cd /tmp/bincode
    marauders set --path . --variant bincode_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/bincode       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/bincode out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant bincode_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/bincode_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/apich-organization/bincode.
