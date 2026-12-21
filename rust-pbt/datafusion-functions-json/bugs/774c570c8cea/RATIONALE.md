# Rationale

v0.56.0 already contained the fix; I reverted it in two places.

1. `tree/src/json_get.rs` (`build_union`): fix hunk 1 replaced `todo!("BigInt not supported yet")` with an `i64::try_from` conversion that falls back to `get_err!()`. I restored the `todo!()` arm for `NumberInt::BigInt`. Any integer jiter returns as `BigInt` now panics. That includes values that fit in i64 and values outside its range.
2. `tree/src/json_get_int.rs` (`jiter_json_get_int`): fix hunk 2 replaced `get_err!()` with `i64::try_from(b).map_err(|_| GetError)`. I restored `NumberInt::BigInt(_) => get_err!()`. In v0.56.0 this arm sits inside a `NumberAny` match, so I restored it as `NumberAny::Int(NumberInt::BigInt(_))`. In-range BigInt values now give null instead of the integer.

Oracle tests that fail (from `./check.sh`): `test_json_get_out_of_range_int` and `test_json_get_out_of_range_int_neighbours`. Both panic with `BigInt not supported yet`.

The other two oracle tests did not show up in the failure list I saw: `test_json_get_large_int` and `test_json_get_out_of_range_int_typed`. `check.sh` also reported failures in `--lib` and `--test json_robustness`, which I did not inspect.
