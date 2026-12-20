# libp2p libp2p-identity-v0.3.1 workload

8 historical bugs in [libp2p](https://github.com/libp2p/rust-libp2p), each re-injected into **libp2p libp2p-identity-v0.3.1**
(git ba9f1794be32) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 8 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on libp2p-identity-v0.3.1
  - adapted: re-expressed on libp2p-identity-v0.3.1 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2019: 1, 2023: 2, 2024: 1, 2025: 1, 2026: 3
- Symptoms: 4 wrong_result, 2 panic, 2 hang
- Caught by one of libp2p's own property tests (up to 100000 cases): 0 of 8

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean libp2p-identity-v0.3.1 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/libp2p                 # libp2p-identity-v0.3.1 + the Marauders variants + Cargo.lock
    cd /tmp/libp2p
    marauders set --path . --variant libp2p_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/libp2p       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/libp2p out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant libp2p_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/libp2p_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/libp2p/rust-libp2p.
