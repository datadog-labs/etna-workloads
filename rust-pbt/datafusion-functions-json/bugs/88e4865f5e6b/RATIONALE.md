# Rationale
Fix added `DataType::Null => null_result::<R>(len)` arms to `invoke_array_array` and `invoke_array_scalars` in `src/common.rs`, plus the `null_result` helper. In v0.56.0 the code had moved (arms in `zip_apply` dispatch at ~line 315 and the scalar-path dispatch at ~line 398). I removed both arms and the now-unused helper, so a `NullArray` JSON input falls through to the `other =>` branch and errors ("unexpected json array type Null") again.

Failing oracle tests: test_json_as_text_null_array_scalar_path, test_json_get_int_null_array_array_path, test_json_get_null_array_union_return.
