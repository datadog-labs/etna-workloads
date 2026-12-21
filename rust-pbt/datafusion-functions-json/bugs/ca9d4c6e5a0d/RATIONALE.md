# Rationale
v0.56.0 already contained the fixed match arms; I restored the pre-fix ones.

- `tree/src/json_get_int.rs` (`jiter_json_get_int`): reverses the fix hunk in `src/json_get_int.rs`. `Peek::Minus` is back in the reject-list, so negative numbers hit `get_err!()` and return null.
- `tree/src/json_get_float.rs` (`jiter_json_get_float`): reverses the fix hunk in `src/json_get_float.rs`, same change.

The old comment and arm layout are restored too. Nothing else changed.

Failing oracle test: `test_json_get_negative_number` (in `tests/main.rs`, target `--test main`). `check.sh` reports that target as failed.
