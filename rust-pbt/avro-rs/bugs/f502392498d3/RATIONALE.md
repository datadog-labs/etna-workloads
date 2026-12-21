# Rationale

Changed file: `tree/avro/src/schema/resolve.rs`, `resolve_names`.

The fix (#444) added `|| known_schemata.contains_key(&fully_qualified_name)` to the
duplicate-name check in two places. I removed it in both:

1. Enum/Fixed/Uuid-fixed/Decimal-fixed/Duration arm: the condition is back to
   `names.contains_key(..)` only. This reverses the first fix hunk.
2. Record arm: same revert, reversing the second fix hunk.

A new named schema that clashes with a name in `known_schemata` no longer yields
`AmbiguousSchemaDefinition`. It is silently accepted, as before the fix.
The `Ref` arm still consults `known_schemata`, as it did before the fix.

Oracle test expected to fail: `avro_rs_444_do_not_allow_duplicate_names_in_known_schemata`
(`unwrap_err()` panics because resolution now succeeds).
