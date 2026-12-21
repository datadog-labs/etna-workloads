# Rationale

Fix: `json_get_int` reads an integral JSON float (`1.0`, `2e3`) as an integer. Pre-fix, it used `jiter.known_int`, which errors on floats, so they became NULL.

Changed hunks, all in `tree/src/json_get_int.rs`:

1. Import `NumberAny` removed again, which reverses the fix's `use jiter::{NumberAny, NumberInt, Peek}`.
2. `jiter.known_number(peek)?` with `NumberAny::Int(..)` arms is back to `jiter.known_int(peek)?` with `NumberInt::{Int, BigInt}` arms. This reverses the fix's switch to `known_number`.
3. The `NumberAny::Float(f) => float_to_int(f)` arm is removed. A float is now an error (NULL), as before the fix.
4. `float_to_int` is marked `#[cfg(test)]`. It is no longer called from non-test code, and the in-module unit test still uses it. This only avoids a dead-code warning.

The `json_get` cast path goes through `json_get_int` and is covered by the same change.

Oracle test expected to fail: `test_json_get_int_integral_float`. For example, `json_get_int('{"foo": 1.0}', 'foo')` returns NULL instead of 1.
