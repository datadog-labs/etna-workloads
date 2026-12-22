# iroh-blobs v0.105.0 workload

10 historical bugs in [iroh-blobs](https://github.com/n0-computer/iroh-blobs), each re-injected into **iroh-blobs v0.105.0**
(git 7a7c410f31c9) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 10 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on v0.105.0
  - adapted: re-expressed on v0.105.0 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2026: 10
- Symptoms: 4 panic, 3 error_handling, 2 hang, 1 wrong_result
- Caught by one of iroh-blobs's own property tests (up to 100000 cases): 0 of 10

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean v0.105.0 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/iroh-blobs                 # v0.105.0 + the Marauders variants + Cargo.lock
    cd /tmp/iroh-blobs
    marauders set --path . --variant iroh_blobs_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/iroh-blobs       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/iroh-blobs out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant iroh_blobs_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/iroh_blobs_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/n0-computer/iroh-blobs.
