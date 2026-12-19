# rustcrypto-formats x509-cert/v0.3.2 workload

34 historical bugs in [rustcrypto-formats](https://github.com/rustcrypto/formats), each re-injected into **rustcrypto-formats x509-cert/v0.3.2**
(git 5c1cd0e4565d) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 27 verbatim, 7 adapted
  - verbatim: the upstream fix's implementation hunks, reversed on x509-cert/v0.3.2
  - adapted: re-expressed on x509-cert/v0.3.2 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2021: 2, 2022: 3, 2023: 1, 2024: 1, 2025: 3, 2026: 24
- Symptoms: 15 wrong_result, 11 error_handling, 7 panic, 1 crash_or_ub
- Caught by one of rustcrypto-formats's own property tests (up to 100000 cases): 4 of 34 (configured counts of the catching properties: 256)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean x509-cert/v0.3.2 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/rustcrypto-formats                 # x509-cert/v0.3.2 + the Marauders variants + Cargo.lock
    cd /tmp/rustcrypto-formats
    marauders set --path . --variant rustcrypto_formats_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/rustcrypto-formats       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/rustcrypto-formats out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant rustcrypto_formats_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/rustcrypto_formats_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/rustcrypto/formats.
