# Rationale

Fix #2445 replaced the "map `\0` to `'0'`" workaround with "ignore JSON paths containing `\0`". Reverted:

1. `columnar/src/columnar/writer/serializer.rs` `prepare_key`: restored the replacement of 0 bytes by `b'0'` in the column key (reverses the fix hunk that removed it). Two distinct column names (`\0B` vs `0B`) can then yield the same key, so duplicate or out-of-order sstable keys occur.
2. `columnar/src/columnar/writer/mod.rs` `serialize`: removed the `continue` for column names containing `JSON_END_OF_PATH` (and the now-unused import), reversing the fix's added skip.
3. `src/core/json_utils.rs` `index_json_object`: removed the skip of path segments containing `\0` (and the unused import), reversing the fix's added skip.

The fix's `Term::append_path` change (old replace vs new assert) already lives in 0.27.0 as the replace code in `JsonTermSerializer::append_json_path` (`src/postings/json_postings_writer.rs`), so it is left unchanged. It is the pre-fix behaviour.

Oracle tests failing: `test_bug_2442_reserved_character_fast_field`, `test_json_field_null_byte_is_ignored`. (`test_bug_2442_reserved_character_columnar` still passes.)
