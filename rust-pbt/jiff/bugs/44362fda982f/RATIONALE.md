# Rationale

The 1.1.1 tree already contained the fix, so each change below reverses one fix hunk.

1. `span.rs` `unit_start_and_end`: restored the `assert_ne!(relative0, relative1, ...)` in place of the `ZeroLengthUnit` error return. When a time zone skips a whole day, the two endpoints are equal and rounding or totaling panics instead of returning an error. (The `ZeroLengthUnit` variant is left in place, so it is now unused.)
2. `span.rs` `Nudge` (day nudge): `day_delta = sign.as_i32()` became `day_delta += 1`. This is the pre-fix computation, and it grows the day count by +1 even for negative spans.
3. `zoned.rs` `ZonedDateTime::since`: restored the old code, `-until_with_largest_unit(self)?` followed by `round(relative(self))`. It negates before rounding and no longer uses `negate_rounding_mode`. (`negate_rounding_mode` is still used by `civil`.)

Oracle tests that now fail (3 of 3):
- `span::tests::test_round_and_total_skipped_day`
- `zoned::tests::since_rounds_across_midnight`
- `zoned::tests::since_rounds_across_skipped_day`
