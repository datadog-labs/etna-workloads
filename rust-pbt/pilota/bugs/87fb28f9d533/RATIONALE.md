# Rationale

Changed: `tree/pilota-thrift-parser/src/parser/ty.rs`, `impl Parser for Ty`.

Reverses the `ty.rs` hunk of the fix. The 11 primitive type parsers (string, void, byte, bool, binary, i8, i16, i32, i64, double, uuid) went back from `tuple((tag(X), peek(not(alphanumeric_or_underscore))))` to a bare `tag(X)`. The primitive keyword is then matched as a prefix, so a type such as `bytet_i.Injection` parses as `byte` followed by `t_i.Injection`. This is the pre-fix behaviour: the match is not exact.

The helper `alphanumeric_or_underscore` and the `not`/`peek` imports are left in place. The `Scope` hunk in namespace.rs is not reversed because 0.12.3 parses scopes with `take_while1`, so that bug does not exist there. The version bumps are not code.

Oracle test that fails: `parser::struct_::tests::test_ty`.
