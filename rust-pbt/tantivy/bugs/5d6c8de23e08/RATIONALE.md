# Rationale

Reintroduced bug: float handling not aligned to the columnar coercion rules (canonical numeric representation).

1. `tree/columnar/src/value.rs`, `NumericalValue::normalize`: for `U64(val) > i64::MAX` it returns `F64(val as f64)` again, instead of `U64(val)` (reverses fix hunk `-F64(val as f64) / +U64(val)`). Large u64 values lose precision/type.
2. `tree/src/core/json_utils.rs`, `index_json_value`, `ReferenceValueLeaf::F64`: removed the `NumericalValue::F64(val).normalize()` canonicalisation and index the raw f64 with `append_type_and_fast_value(val)` (reverses the fix's added match block). The document `{"key": 1.0}` is indexed as f64 while the query `key:1` is canonicalised to i64, so they no longer match.

(The `is_finite` guard and query-side changes were left untouched; they are not needed to restore the bug.)

Failing oracle tests: `test_json_number_ambiguity` (hunk 2), `test_normalize_numerical` (hunk 1).
