# Rationale

Changed: `tree/src/cell.rs`, `Cell::append_char`. Removed the block that, when the appended char is U+FE0F, re-sets the wide flag from `self.contents().width() > 1`.

Reverses the fix's new promotion logic in `Screen::text`'s combining branch (promote a narrow cell to wide when appending a combiner makes its string width > 1). In v0.18.1 that logic lives in `Cell::append_char` (the wide flag) plus `Parser::text` (which then widens/wraps and calls `text_cleanup` to add the continuation cell and clear the orphaned one). Removing the flag update restores pre-fix behaviour: base char + VS16 stays a single narrow cell and later columns shift by one. `text_cleanup` never sees a narrow→wide transition, so no continuation is created.

Failing oracle tests (tests/emoji_width.rs): `vs16_emoji_occupies_two_columns`, `vs16_promotion_over_existing_wide_char_does_not_orphan_continuation` (the `emoji_width` target fails).
