# Rationale

Fix: "Keep the cast when folding json_get". Before the fix, `optimise_json_get_cast` replaced `json_get(..)::T`
with the typed accessor and always dropped the cast, even when the accessor returns a different type
(e.g. `::int` -> `json_get_int` returns Int64; `::varchar`/Float32/Decimal likewise). The fix added `Folded::{Exact,Narrowing}`
and kept the cast for Narrowing.

## Changed hunk (tree/src/rewrite.rs, `optimise_json_get`)
The comparison of the accessor's return type with `cast_to` (choosing `Narrowing` vs `Exact`) is replaced by
always returning `Folded::Exact(accessor)`. This reverses the fix's `if returns == *cast_to {Exact} else {Narrowing}`:
the cast is always dropped, so the expression type/value changes for narrowing casts (Int32, Float32, Decimal, etc.),
as in the pre-fix plain substitution. This applies to Cast and TryCast (the arrow_cast path is unaffected as it keeps its type argument).

## Failing oracle tests
every_cast_spelling_folds_as_documented, narrowing_cast_preserves_type_and_narrows,
narrowing_cast_still_avoids_the_union, prop_fold_is_invisible
