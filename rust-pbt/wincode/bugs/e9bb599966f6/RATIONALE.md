# Rationale
All changes in `tree/wincode/src/schema/impls.rs`, reversing the fix's hunks:

- Re-added `const DURATION_SIZE = size_of::<u64>() + size_of::<u32>()` (fix removed it).
- `Duration` SchemaWrite: `TYPE_META` back to `Static { size: DURATION_SIZE }` regardless of int encoding, and `size_of` returns `DURATION_SIZE` (reverses the match on u64/u32 metas and the dynamic size computation).
- `Duration` SchemaRead and `SystemTime` SchemaRead/SchemaWrite: `TYPE_META` back to the static 12-byte value; `SystemTime::size_of` returns `DURATION_SIZE` again.

Result: under varint encoding the type claims a fixed 12-byte size, so derived structs use a mis-sized trusted window.

Oracle tests failing: `test_duration_varint_type_meta_dynamic`, `test_system_time_varint_type_meta_dynamic`.
Side effect: the existing `test_system_time_before_epoch_errors` also fails, because the pre-fix `size_of` didn't check for pre-epoch times.
