# crypto-bigint v0.7.12 workload

15 historical bugs in [crypto-bigint](https://github.com/rustcrypto/crypto-bigint), each re-injected into **crypto-bigint v0.7.12**
(git 4be8c5cefdc8) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 15 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on v0.7.12
  - adapted: re-expressed on v0.7.12 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 15
- Symptoms: 10 wrong_result, 5 panic
- Caught by one of crypto-bigint's own property tests (up to 100000 cases): 1 of 15 (configured counts of the catching properties: 256)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean v0.7.12 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/crypto-bigint                 # v0.7.12 + the Marauders variants + Cargo.lock
    cd /tmp/crypto-bigint
    marauders set --path . --variant crypto_bigint_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/crypto-bigint       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/crypto-bigint out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant crypto_bigint_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/crypto_bigint_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/rustcrypto/crypto-bigint.
