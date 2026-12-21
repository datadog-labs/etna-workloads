# Rationale

Bug reintroduced: the text parser has no nesting limit (fix: "Limit nesting to 512 levels in the text parser ... `Error::RecursionLimitExceeded`").

Changed hunks, both in `tree/src/parser.rs`:

- `parse_json_array` and `parse_json_object`: `self.depth = enter_container(self.depth)?;` is replaced by `self.depth += 1;`.
  This reverses the fix hunks in `src/parser.rs` that added the `depth` field and the `enter_container` call when entering an array or object. Before the fix there was no depth check. The counter is still incremented, so the code stays consistent, but the limit is never enforced. Deeply nested text is accepted, which can overflow the stack.

Oracle test that fails: `malformed::text_parsers_enforce_nesting_limit`. It expects `RecursionLimitExceeded` at 513 levels and gets `Ok`.
