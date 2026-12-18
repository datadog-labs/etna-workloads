# Rationale

Changed: `tree/roaring/src/bitmap/store/bitmap_store.rs`, `BitmapStore::intersection_len_interval`.

Reverses the fix hunk `@@ -341,10 +341,11 @@ impl BitmapStore` of fix.patch. v0.12.0 had the fixed form
(`if i == 0` / `if i == end_id - start_id`, with a mask that includes `end_bit`). I restored the
pre-fix code:

- `i` is the enumerate index relative to `start_id`, but it is compared against absolute `start_id`/`end_id`,
  so the start mask is applied to the wrong word.
- The `else if` means that a word that is both first and last never gets the end mask.
- The end mask `!(u64::MAX << (64 - end_bit))` is wrong for the end word.

So `intersection_len_interval` miscounts bits for intervals that don't start at word 0 or that span words.

Failing oracle tests: `intersection_len_bitmap_3`, `_4`, `_5`, `_6` (4 of 10 oracle tests found fail).
