# re_arrow2 commit 2f53aece5898 workload

7 historical bugs in [re_arrow2](https://github.com/rerun-io/re_arrow2), each re-injected into **re_arrow2 commit 2f53aece5898**
(git 2f53aece5898) as a patch, for evaluating testing tools, in particular
property-based testing. Every bug comes from an upstream fix commit; the injection
brings back the behaviour that commit fixed.

- Provenance: 7 verbatim
  - verbatim: the upstream fix's implementation hunks, reversed on commit 2f53aece5898
  - adapted: re-expressed on commit 2f53aece5898 by a Claude agent (Sonnet) where the old hunks
    no longer apply; RATIONALE.md maps each hunk to the fix. Anchored: at the original
    fix commit, reversing the fix's implementation hunks fails the same oracle tests.
- Fix years: 2021: 2, 2022: 2, 2023: 3
- Symptoms: 5 wrong_result, 1 error_handling, 1 panic
- Caught by one of re_arrow2's own property tests (up to 100000 cases): 0 of 7

Every bug is strict: a Rust test that the upstream fix added or changed fails with
the injection and passes on clean commit 2f53aece5898 (both in two runs), and triage labels the
fix a bug fix. The oracle is that test (`oracle.json`).

## Use

    bin/setup.sh /tmp/re_arrow2                 # commit 2f53aece5898 + the Marauders variants + Cargo.lock
    cd /tmp/re_arrow2
    marauders set --path . --variant re_arrow2_<id>   # or: bin/apply.sh <id> <tree>
    bin/check-test.sh <id> /tmp/re_arrow2       # 1 = an oracle test fails
    bin/check-pbt.sh /tmp/re_arrow2 out.jsonl  # per-property failure rates (etna-mode runner)
    marauders unset --path . --variant re_arrow2_<id>

Builds use stable Rust (1.100) with the shipped Cargo.lock and `cargo test --tests --workspace`.

## Per bug (bugs/<id>/)

- injection.patch (also patches/re_arrow2_<id>.patch)
- meta.json: fix commit, date, subject, references, first release containing the fix,
  provenance, labels (kind, symptom), injected and fix files, locality, anchor
- oracle.json: the upstream tests that fail
- pbt.json: the property-test measurement (which of the crate's properties catch the
  bug, their configured case counts, per-case failure rates, and the chance one suite
  run catches it at the configured counts and at 10 to 100000 cases)
- RATIONALE.md (adapted only)

The id is the first 12 hex digits of the fix's commit in https://github.com/rerun-io/re_arrow2.
