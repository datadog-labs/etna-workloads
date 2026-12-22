# pilota pilota-0.12.3 workload

3 historical bugs in [pilota](https://github.com/cloudwego/pilota), each re-injected into **pilota pilota-0.12.3**
(git 18458fa0d795) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 2 verbatim, 1 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on pilota-0.12.3
  - adapted: re-expressed on pilota-0.12.3 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2024: 2, 2025: 1
- Symptoms: 2 error_handling, 1 wrong_result
- Caught by one of pilota's own property tests (up to 100000 cases): 0 of 3

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean pilota-0.12.3 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/pilota                 # pilota-0.12.3 + the Marauders variants + Cargo.lock
    cd /tmp/pilota
    marauders set --path . --variant pilota_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/pilota       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/pilota out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant pilota_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/pilota_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/cloudwego/pilota.
