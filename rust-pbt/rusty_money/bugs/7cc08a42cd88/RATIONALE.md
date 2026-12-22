# Rationale

v0.5.1 already contains most of the fix (exact i128 arithmetic, overflow errors). The remaining
piece of the fix that could be reversed is the `allocate` share computation.

Changed hunk (`tree/src/money.rs`, `allocate`): the fix replaced `floor(total * weight / sum)`
(old code multiplied the full minor-unit total by the weight) with
`quotient * weight + residual * weight / denominator`, which avoids multiplying the full total.
I restored the old computation in i128 (`total_minor.checked_mul(weight)` then `div_euclid(denominator)`),
and removed the now-unused `quotient`/`residual` bindings. Large totals times large weights
now overflow i128 and return `MoneyError::Overflow` (or fail) where the fixed code succeeds.

Failing oracle tests:
- `single_recipient_handles_large_scaled_totals`
- `whole_unit_allocations_match_integer_oracle`
