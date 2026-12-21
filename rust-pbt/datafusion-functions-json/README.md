# datafusion-functions-json v0.56.0 workload

13 historical bugs in [datafusion-functions-json](https://github.com/datafusion-contrib/datafusion-functions-json), each re-injected into **datafusion-functions-json v0.56.0**
(git 62facb6752aa) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 10 adapted, 3 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on v0.56.0
  - adapted: re-expressed on v0.56.0 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2024: 1, 2025: 2, 2026: 10
- Symptoms: 9 wrong_result, 3 error_handling, 1 panic
- Caught by one of datafusion-functions-json's own property tests (up to 100000 cases): 7 of 13 (configured counts of the catching properties: 48, 96, 256)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean v0.56.0 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/datafusion-functions-json                 # v0.56.0 + the Marauders variants + Cargo.lock
    cd /tmp/datafusion-functions-json
    marauders set --path . --variant datafusion_functions_json_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/datafusion-functions-json       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/datafusion-functions-json out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant datafusion_functions_json_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/datafusion_functions_json_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/datafusion-contrib/datafusion-functions-json.
