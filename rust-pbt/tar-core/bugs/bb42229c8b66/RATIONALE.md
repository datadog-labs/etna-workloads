# Rationale

Changed only `parse_numeric` in `tree/src/lib.rs`. The encoder (`encode_numeric`) was already redesigned in etna-base (0x80 marker byte, 56-bit payload), so the fix's encoder hunk has no counterpart there.

1. Removed the explicit `bytes[0] & 0x40 != 0` negative-rejection block. This reverses the fix's first `parse_numeric` hunk. Without it, 0xff-prefixed negatives are accepted.
2. Replaced `checked_mul(256)` with `checked_shl(8)`. This reverses the second part of that hunk. `checked_shl` only validates the shift count, so it never detects u64 overflow.

Together, `[0xff; 8]` decodes as a huge positive value (i64::MAX) instead of returning InvalidOctal. This is the bug the fix describes.

Oracle tests that fail:
- test_base256_negative_is_rejected
- test_base256_negative_short_field_rejected
- test_base256_negative_short_field_large_value_rejected
