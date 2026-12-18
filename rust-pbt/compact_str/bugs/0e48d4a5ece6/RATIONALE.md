# Rationale

Changed: `CompactString::retain` in `tree/compact_str/src/lib.rs`.

Fix hunk reversed: the fix introduced a `SetLenOnDrop` guard so the length is set
even if the predicate panics. I removed the guard and its `Drop` impl and went
back to plain local `src_idx`/`dst_idx` counters, with `set_len(dst_idx)` called
only after the loop finishes. This is the pre-fix structure. The v0.10.0 body
(raw-pointer suffix reading) is kept as is.

Effect: if the predicate panics, the length is not updated. Characters already
compacted leave the buffer holding stale or duplicated bytes under the old
length, so the string can be invalid UTF-8.

Oracle test failing: `tests::test_retain` (the final from_utf8 assertion).
