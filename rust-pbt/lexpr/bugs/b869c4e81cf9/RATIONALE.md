# Rationale

All changes are in `tree/lexpr/src/parse/`; each reverses part of the "wrinkles" fix. The fix is already in v0.1.3 in moved form.

1. `read.rs`, `IoRead::parse_symbol_bytes` and both branches of `SliceRead::parse_symbol_bytes`: removed the `scratch == b"."` / `borrowed == b"."` checks that return `ErrorCode::InvalidSymbol`. This reverses fix hunks to `read.rs`, so a lone `.` is accepted as a symbol again (the old `FIXME`).
2. `mod.rs`, `parse_list` and the vector-parsing twin: removed the `if !have_value { return Err(ExpectedSomeValue) }` check after a delimited `.`. This reverses the `mod.rs` list hunk. `(. foo)` and `#(. foo)` are accepted again, which is the "invalid dot syntax accepted" bug.

## Failing oracle tests
- `test_symbols`
- `test_list_peculiar`
- `test_vector_peculiar`
