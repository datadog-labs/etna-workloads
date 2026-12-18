# Rationale

In 0.27.0 the `Key::I64`/`Key::U64` variants and `normalize()` already exist, so the only part of the fix still reversible is the term aggregation's numeric bucket-key construction (fix hunk in `SegmentTermCollector` that replaced `f64_from_fastfield_u64` + `IntermediateKey::F64` with U64/I64/normalized keys).

## Changed hunk
`src/aggregation/bucket/term_agg/mod.rs`, final `else` branch of the segment-result conversion (U64/I64 columns): instead of building a `NumericalValue` from the u64/i64 and normalizing it into a U64/I64 key, convert through `f64_from_fastfield_u64` and emit `IntermediateKey::F64(val)` (import restored on line 28). This is the pre-fix behaviour: all numeric term keys returned as f64, so large u64 values lose precision, and integer keys serialize as floats.

## Oracle tests failing
- `aggregation::bucket::term_agg::tests::terms_aggregation_u64_value`
- `aggregation::agg_tests::test_aggregation_on_json_object_mixed_numerical_segments`
