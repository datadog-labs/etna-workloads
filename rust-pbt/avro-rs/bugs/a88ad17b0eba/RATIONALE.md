# Rationale

Fix: array/map decoding bounded block counts only with `safe_len` (byte-count semantics), so
`reserve(len)` could allocate far above `max_allocation_bytes`. The fix added
`safe_collection_len` checks and `reserve_exact` for arrays.

In rel/release-0.23.0 (`avro/src/decode.rs`, `decode_internal`) the fix was present, plus a newer
per-datum budget (`ctx.debit_items`) that independently enforces the same bound. Both must go for
the bug to reappear.

Changed hunks:
- Array branch: removed the `safe_collection_len::<Value>(total)` check (with the `total` computation),
  `ctx.debit_items::<Value>(len)`, and restored `items.reserve(len)` in place of `reserve_exact`.
  Reverses fix hunk 2 (decode.rs array).
- Map branch: removed `safe_collection_len::<(String, Value)>(total)` and
  `ctx.debit_items::<(String, Value)>(len)`. Reverses fix hunk 3 (decode.rs map).
- Import: dropped `safe_collection_len` from the `util` import. Reverses hunk 1.
  (`safe_collection_len` itself is left in util.rs, as it was unused pre-fix.)

Oracle result (./check.sh): 5 oracle tests found, 1 fails:
- `test_decode_array_of_null_huge_count_is_rejected` FAILS: a 200,000,000-count `array<null>` block is
  accepted by `reserve(len)` (zero-byte elements, so nothing bounds the count except `safe_len`).

The other oracle tests still pass (the long/map huge-count tests still error, since the elements are
missing from the payload and decoding hits EOF; `i64::MIN` and the small-array test are unaffected).
