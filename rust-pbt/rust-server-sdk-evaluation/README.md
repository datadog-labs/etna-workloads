# rust-server-sdk-evaluation 2.3.1 workload

2 historical bugs in [rust-server-sdk-evaluation](https://github.com/launchdarkly/rust-server-sdk-evaluation), each re-injected into **rust-server-sdk-evaluation 2.3.1**
(git 977833d5aa8f) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 2 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on 2.3.1
  - adapted: re-expressed on 2.3.1 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2023: 1, 2026: 1
- Symptoms: 2 wrong_result
- Caught by one of rust-server-sdk-evaluation's own property tests (up to 100000 cases): 0 of 2

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean 2.3.1 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/rust-server-sdk-evaluation                 # 2.3.1 + the Marauders variants + Cargo.lock
    cd /tmp/rust-server-sdk-evaluation
    marauders set --path . --variant rust_server_sdk_evaluation_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/rust-server-sdk-evaluation       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/rust-server-sdk-evaluation out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant rust_server_sdk_evaluation_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/rust_server_sdk_evaluation_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/launchdarkly/rust-server-sdk-evaluation.
