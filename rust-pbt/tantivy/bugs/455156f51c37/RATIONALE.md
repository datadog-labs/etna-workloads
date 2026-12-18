# Rationale

Bug: before #2416, the lenient parser flagged "parsed possible invalid field as term" in `literal_no_group_infallible`, by checking whether the parsed literal's *text* contained `:`. That check also fires for escaped colons (`abc\:def` → `abc:def`), so valid escaped input was reported as an error.

Changes in `tree/query-grammar/src/query_grammar.rs`:

1. `word_infallible`: removed the `emit_error && (unescaped ':' ...)` block (and renamed the now-unused param to `_emit_error`). This reverses the fix hunk that added the escape-aware colon check in `word_infallible`.
2. `literal_no_group_infallible`: re-added the old check (`literal.phrase.contains(':') && delimiter == None && field_name.is_none()`), reversing the fix hunk that deleted it. It runs on the already-unescaped text, so escaped colons wrongly trigger the error.

Oracle tests that fail: `query_grammar::test::test_queries_with_colons` (verified with `cargo test --offline -p tantivy-query-grammar --lib`: 53 passed, 1 failed). `test_invalid_field` still passes, since it only asserts that `!bc:def` is an error.
