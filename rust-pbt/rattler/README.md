# rattler rattler_git-v0.4.5 workload

3 historical bugs in [rattler](https://github.com/conda/rattler), each re-injected into **rattler rattler_git-v0.4.5**
(git 514407eb0a4b) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 3 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on rattler_git-v0.4.5
  - adapted: re-expressed on rattler_git-v0.4.5 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2025: 1, 2026: 2
- Symptoms: 2 wrong_result, 1 crash_or_ub
- Caught by one of rattler's own property tests (up to 100000 cases): 0 of 3

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean rattler_git-v0.4.5 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/rattler                 # rattler_git-v0.4.5 + the Marauders variants + Cargo.lock
    cd /tmp/rattler
    marauders set --path . --variant rattler_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/rattler       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/rattler out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant rattler_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests -p rattler --all-features`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/rattler_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/conda/rattler.
