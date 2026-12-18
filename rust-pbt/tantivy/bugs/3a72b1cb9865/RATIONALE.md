# Rationale

Changed `field_name()` in `tree/query-grammar/src/query_grammar.rs` (the nom port of the
`field()` parser that the fix modified).

- Fix hunk: `letter()` -> `letter().or(char('_'))` for the first char. Reversed by rejecting `_`
  as a first character (`*c != '-' && *c != '_'`).
- Fix hunk: rest-of-name `satisfy(alnum || '_' || '-')` (adds `-`). Reversed by rejecting `-`
  in subsequent characters (`simple_char` verified `!= '-'`).

The other fix hunks (schema validator regex, `assert!(is_valid_field_name)` in constructors) are
already generalised/moved in 0.27.0 (`FieldEntry::new` asserts; the validator is more permissive),
so no recognisable pre-fix form was restored there.

Oracle tests expected to fail: `test_field_name` (`_my_field:a` no longer parses).
`test_occur_symbol` / `test_invalid_field_name_should_panic` are unaffected.
