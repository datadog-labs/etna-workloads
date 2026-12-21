# Rationale

Changed: `tree/src/common.rs`, `invoke_array_scalars` (dictionary branch, ~line 389).
`Ok(Arc::new(remap_dictionary_key_nulls(keys, values)))` -> `Ok(Arc::new(DictionaryArray::new(keys, values)))`.

This reverses the fix's one call-site hunk (`DictionaryArray::new(keys, values)` -> `remap_dictionary_key_nulls(keys, values)`).
The helper itself still exists in v0.56.0 (and is used by `wrap_as_large_dictionary`), so only the call site is reverted.
Result dictionaries again can have keys pointing at null values.

Failing oracle test: `test_dict_get_no_null_values` (via `check_for_null_dictionary_values`).
