# leb128 0.2.7 workload

1 historical bugs in [leb128](https://github.com/gimli-rs/leb128), each re-injected into **leb128 0.2.7**
(git 0ead770972af) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 1 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on 0.2.7
  - adapted: re-expressed on 0.2.7 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2016: 1
- Symptoms: 1 panic
- Caught by one of leb128's own property tests (up to 100000 cases): 1 of 1 (configured counts of the catching properties: 100)

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean 0.2.7 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/leb128                 # 0.2.7 + the Marauders variants + Cargo.lock
    cd /tmp/leb128
    marauders set --path . --variant leb128_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/leb128       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/leb128 out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant leb128_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/leb128_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/gimli-rs/leb128.
