# Rationale

Changed: `tree/src/dist/exponential.rs`, `ln_f` in `impl_traits!` (HasDensity).

Fix hunk reversed: the fix added `if x < &0.0 { f64::NEG_INFINITY } else { ... }` to `Exponential::ln_f`, so values outside the support [0, ∞) return -inf. Before the fix, `ln_f` was just `rate.ln() - rate * x`. In v0.20.2 the formula is `rate.mul_add(-x, rate.ln())`, so I removed the support check and kept that expression. Negative `x` now gives a finite ln_f instead of -inf.

The other fix hunk (`use std::f64;`) is an import and has no behavioural effect.

Failing oracle test: `dist::exponential::tests::ln_f`. It fails on `assert_eq!(expon.ln_f(&-1.0_f64), f64::NEG_INFINITY)`.
