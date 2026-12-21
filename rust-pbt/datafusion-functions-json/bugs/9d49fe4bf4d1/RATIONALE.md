# Rationale

Bug: dictionary *scalar* JSON arguments were not re-wrapped as dictionaries, so the value disagreed with the type declared by `return_type_check` (which still declares `Dictionary(Int64, _)`).

Changes (all in `tree/src/common.rs`):

1. `invoke_scalar_array`: reverses the fix hunk that added `let output = zip_apply(...)?; if returns_dictionary::<R>(..) { wrap_as_large_dictionary(output) }`. It is back to `zip_apply(...).map(ColumnarValue::Array)` with the old FIXME.
2. `invoke_scalar_scalars`: reverses the hunk that wrapped the value in `ScalarValue::Dictionary(Int64, ..)` when `returns_dictionary`. It now always returns the plain `ScalarValue`, as before the fix.

The fix also changed the `invoke_scalar_scalars` signature, the `rewrite.rs` cast folding and the `Utf8View` dictionary array branch. I left those alone because the scalar-wrapping behaviour doesn't depend on them.

Oracle tests that fail (confirmed by `./check.sh`): `test_dict_scalar_json` and `test_cast_json_get_dict_to_utf8` in `tests/main.rs`, with the planning-time type assertion `Function 'json_get' returned value of type Union(..) while Dictionary(Int64, Union(..)) was promised`. The `json_robustness` target also failed.
