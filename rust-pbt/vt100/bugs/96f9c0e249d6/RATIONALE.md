# Rationale

Fix hunk (screen.rs): added `vt()`/`ff()` handlers and dispatched control bytes 11 and 12 to them (both behave as LF).
In v0.18.1 the dispatch lives in `tree/src/perform.rs` `execute`. I removed the `11 => self.vt()` and `12 => self.ff()` arms, so bytes 11/12 fall to the `_ => unhandled_control` arm and are ignored, as before the fix. The `vt`/`ff` methods in screen.rs remain but are unused by dispatch.

The fix's test hunks (tests/control.rs) are not touched.

Failing oracle tests: `vt` and `ff` (in tests/control.rs); `lf` still passes.
