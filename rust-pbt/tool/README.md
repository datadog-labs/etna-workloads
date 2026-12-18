# rust-pbt pipeline

Mines, injects, verifies and measures historical bugs for Rust crates with
proptest or quickcheck property tests. State lives in `~/pbt/` (`src/` full
clones, `work/` worktrees and target dirs, `state/<target>/`).

| Stage | Command | Output (`state/<target>/`) |
|---|---|---|
| setup | `etna.py setup <target> <tag> [subdir] [main-pkg] [cargo-args]` | worktree at the release, Cargo.lock (upstream or generated), etna-mode runners, baseline test results, two clean etna-mode runs |
| mine | `etna.py mine <target> --broad` | `candidates.jsonl`; `bugs/<id>/fix-impl.patch`, `injection.patch` for verbatim reversals |
| gate | `etna.py gate <target>` | `bugs/<id>/gate.json`: build, full suite, failing fix-added tests (strict) |
| measure | `etna.py measure <target>` | `bugs/<id>/etna-<seed>.jsonl`: one line per property run |
| coverage | `coverage.py run/score <target>` | functions the property tests execute; per-candidate reach |
| triage | `triage.py prompts …` / `triage.py run <dir> [budget]` | kind, symptom, summary per fix (Claude, Sonnet) |
| adapt | `adapt_rs.py run <target>` | agent-written injection + RATIONALE.md for fixes that no longer apply |
| anchor | `anchor.py run <target>` | `bugs/<id>/anchor.json` for adapted strict bugs |
| confirm | `confirm.py run <target>` | `bugs/<id>/confirm.json`: second oracle run |
| analyse | `analyze_etna.py [state]` | detection vs case count |
| export | `export.py [out]` | this directory |

`targets.tsv` lists the pilot targets and their releases.

## The etna-mode runner

`runner_patch.py <orig-crate-dir> <out-dir>` copies a proptest 1.x or
quickcheck 1.x release and adds a mode that is off unless `ETNA_PBT_LOG` is
set. With it set, every property run ignores its configured count and runs up
to `ETNA_PBT_CASES` cases (default 100000) or `ETNA_PBT_TIME_MS` (default
10000 in the pipeline), keeps going after failures without shrinking or
persisting, stops early after `ETNA_PBT_MAX_FAILS` failures (default 200),
seeds from `ETNA_PBT_SEED` and the test's name, and appends a JSON line to
`ETNA_PBT_LOG`:

    {"fw":"proptest","test":"tests::prop_x","src":"src/lib.rs","call":0,"configured":256,
     "n":100000,"fails":12,"first_fails":[4711,...],"persisted_n":0,"persisted_fails":0,...}

`runner-config.sh <Cargo.lock>` builds the copies a lockfile needs and prints
a cargo `--config` file that patches them in. Crate-level `deny`/`forbid`
lints in the copies are relaxed to `warn` (a path dependency is not
lint-capped, and new rustc lints would break old releases); nothing else in
the frameworks changes.
