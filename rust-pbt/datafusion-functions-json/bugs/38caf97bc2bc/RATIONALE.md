# Rationale

Fix hunk reversed: `common.rs::invoke`, which dispatches `f(scalar, array)`. Before the fix (#63) a scalar JSON
argument with an array path went through `invoke_scalar`, where `extract_path` mapped the array arg to
`JsonPath::None`. The result was a single scalar instead of one row per path element.

Change in `tree/src/common.rs`: the `(Scalar, JsonPathArgs::Array)` arm of `invoke` now calls
`invoke_scalar_scalars(s, &[JsonPath::None], ..)` instead of `invoke_scalar_array`. This reproduces the old
behaviour (array path becomes a null path step, scalar result) in the current code layout.

Oracle tests that fail: test_lookup_literal_column_matrix, test_lookup_literal_column_matrix_dictionaries.
`test_dict_scalar_json` also fails (it is not in the oracle list).
