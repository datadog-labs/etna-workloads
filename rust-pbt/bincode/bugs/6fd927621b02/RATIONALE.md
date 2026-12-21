# Rationale

The fix introduced `read_uninit`, which never hands uninitialized memory to a safe `Reader::read` (it uses `peek_read` with a bounds-checked copy, or zero-fills first). In v3.2.1 this logic lives in the default `Reader::read_uninit` in `tree/src/de/read.rs`; the callers (impls.rs, bounded.rs, de/mod.rs) already route through it.

## Changed hunk
`tree/src/de/read.rs`, default `Reader::read_uninit`: removed the `peek_read` copy path (with its `source.get(..len)` bounds check) and the `destination.fill(0)` fallback. It now casts the uninitialized destination straight to `&mut [u8]` and calls `self.read(bytes)`.

This reverses the fix hunks in `src/de/read.rs` (the `read_uninit` helper) and the call-site hunks in `impls.rs`/`impl_alloc.rs`. The old call sites did `decoder.reader().read(slice)` on uninitialized memory, which is the same as the default `read_uninit` now doing it. Overriding readers (`SliceReader`, etc.) are unchanged, as before the fix they never saw the problem.

## Oracle tests expected to fail
- `short_peek_results_cannot_cause_out_of_bounds_copies` (no peek bounds check, so no `UnexpectedEnd`)
- `readers_that_do_not_write_cannot_leave_uninitialized_arrays` / `..._vectors_or_strings` (uninitialized bytes are left exposed; Miri-detectable)
- Inspecting-reader tests under Miri (reads of uninitialized bytes)

Result of `./check.sh` is reported separately.
