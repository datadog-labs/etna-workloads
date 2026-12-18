# Rationale

Bug: a VS16 (U+FE0F) arriving after a narrow base char in the last column
used to widen the cell without wrapping it to the next row (the pre-fix code
only promoted when a continuation column existed); the fix made the widened
cell wrap (`vs16_emoji_wrapping`).

Changes:
- `src/cell.rs`: `Cell::set_wide` is `pub(crate)` again (fix hunk made it private `fn set_wide`), so screen code can reset the flag.
- `src/screen.rs` (`WrappedScreen::text`, zero-width branch): if the cell became wide through appending but sits in the last column (no room for a continuation), it is left narrow and the widen/wrap path (`col_wrap(1,false)` + `wrap_widened_cell`, which the fix added in place of the old `cont_col < size.cols` check) is skipped. This mirrors the old `promote` condition `cont_col < size.cols`.

Failing oracle test: `emoji_width::vs16_emoji_wrapping` (the `cell` oracle name is a helper in that file). check.sh reports `--test emoji_width` failed.
