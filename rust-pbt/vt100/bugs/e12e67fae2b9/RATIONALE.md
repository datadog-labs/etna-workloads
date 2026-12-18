# Rationale

Changed hunk: `tree/src/grid.rs`, `Grid::row_set` — removed the `self.row_clamp();` call.

Reverses the fix hunk that added `self.row_clamp()` to `row_set`. Before the fix, VPA (`CSI n d`) set `pos.row` unclamped, so the cursor could be placed off-screen. The `row_clamp` helper is left in place; it is now unused, as it was before the fix introduced it.

Failing oracle test: `row_clamp` (tests/csi.rs). `\x1b[150d` leaves the cursor row at 149 instead of 23.
