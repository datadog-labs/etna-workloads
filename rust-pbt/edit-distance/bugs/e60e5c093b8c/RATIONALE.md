# Rationale

Fix hunk reversed: the fix replaced byte lengths (`a.len()`, `b.len()`) with
character counts (`chars().count()`) for sizing and for the result cell.

Change in `tree/src/lib.rs` (`edit_distance`): `len_a`/`len_b` are computed with
`a.as_ref().len()` / `b.as_ref().len()` (bytes) instead of `chars().count()`.
The rest of the algorithm (which uses `len_b` for buffer size and for the result
`cur[len_b - 1]`, and for the empty-string/swap logic) now operates on byte
lengths, as pre-fix code did. Multi-byte strings therefore return wrong
results (e.g. the result cell is an uninitialised-by-DP column).

Oracle tests failing: `unicode_misc_equal` (plus quickcheck property tests).
