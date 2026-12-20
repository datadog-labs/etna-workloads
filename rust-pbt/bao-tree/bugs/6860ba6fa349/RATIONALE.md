# Rationale

v0.17.0 already contained the fix; the bug is restored by reverting the call sites.

Changed hunks (each reverses the fix's `.ok_or_else(|| EncodeError::missing_hash_pair(node))?` back to `.unwrap()`):
- `src/io/sync.rs` `encode_ranges_impl` (fix hunk @@ -465) and `encode_ranges_validated_impl` (fix hunk @@ -552).
- `src/io/fsm.rs` `encode_ranges` (fix hunk @@ -558) and `encode_ranges_validated` (fix hunk @@ -665).
- `src/io/mixed.rs` `traverse_ranges_validated` (fix hunk @@ -140).

An outboard whose `load` returns `Ok(None)` again panics in the encoders instead of returning an `InvalidData` io error.
The `missing_hash_pair` helper in `error.rs` is left in place (now unused). Docs/comments were not touched.

Failing oracle tests: `io::mixed::tests::outboard_none`, `tests::io::encode_outboard_none_cases`.
