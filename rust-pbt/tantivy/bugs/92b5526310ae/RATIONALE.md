# Rationale

Changed: `tree/src/core/json_utils.rs`, `index_json_value`, `ReferenceValueLeaf::U64` arm.

Reverses the fix hunk in `index_json_value` that added "try to cast u64 to i64" (`if let Ok(i64_val) = val.try_into() { append_type_and_fast_value::<i64> } else { ::<u64> }`).
Pre-fix code always indexed u64 JSON values as u64 terms. I removed the cast and the comment so u64 values are always indexed as u64. Queries prefer i64 terms, so small u64 values (e.g. 55) are no longer found.

The other fix parts are already in 0.27.0 and were not touched: top-level JSON values of any type, and reuse of the positions-per-path map. They are not part of the i64 special case.

Oracle test that fails: `indexer::segment_writer::tests::test_flat_json_indexing`. The query `55` on a `U64(55)` value finds no document.
