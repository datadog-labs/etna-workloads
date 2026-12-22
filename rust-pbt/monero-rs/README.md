# monero-rs v0.22.1 workload

1 historical bugs in [monero-rs](https://github.com/monero-rs/monero-rs), each re-injected into **monero-rs v0.22.1**
(git a723557e23ea) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 1 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on v0.22.1
  - adapted: re-expressed on v0.22.1 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2023: 1
- Symptoms: 1 panic
- Caught by one of monero-rs's own property tests (up to 100000 cases): 1 of 1 (configured counts of the catching properties: 10000)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean v0.22.1 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/monero-rs                 # v0.22.1 + the Marauders variants + Cargo.lock
    cd /tmp/monero-rs
    marauders set --path . --variant monero_rs_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/monero-rs       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/monero-rs out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant monero_rs_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/monero_rs_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/monero-rs/monero-rs.
