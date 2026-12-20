# Rationale

Changed hunk: `crates/quick-junit/src/deserialize.rs`, `build_test_case_status`, match arm
`(None, true, false)` -> `(None, true, _)`.

Reverses the fix's "missing case" (no main status, flaky AND rerun elements). Pre-fix code
returned `Success { flaky_runs }` whenever there was no main status and any flaky run existed,
silently dropping rerunFailure/rerunError elements. Widening the arm to ignore `has_reruns`
restores that: the `(_, true, true)` error arm is no longer reached for `None`.

Failing oracle test: `test_mixed_flaky_and_rerun_without_main_status`
(`test_rerun_without_main_status` still passes, since the pure-rerun case was handled pre-fix too).
