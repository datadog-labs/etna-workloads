# Rationale

Changed `tree/avro_derive/src/enums/plain.rs` (derive for unit-only enums):
- `aliases: #enum_aliases` -> `aliases: None` in the generated `Schema::Enum`.
  Reverses the fix hunk in `get_data_enum_schema_def` that replaced `aliases: None` with the
  derived `#enum_aliases`. The enum's `#[avro(alias = ..)]` attributes are ignored again.
- The `enum_aliases` local was renamed `_enum_aliases` only to avoid an unused-variable warning
  (reverses the fix's new `aliases` parameter / `preserve_vec(aliases)` plumbing).

Oracle tests failing: test_basic_enum_with_aliases, test_basic_enum_with_aliases2
(the struct alias tests still pass).
