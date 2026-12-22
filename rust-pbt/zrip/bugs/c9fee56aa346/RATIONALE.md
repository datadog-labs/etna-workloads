# Rationale
In v0.8.1 the whole fix is already present, but moved. I removed these checks (pre-fix behaviour). The `*_MAX_ACCURACY_LOG` constants and the plumbing for the other fix parts are left in place.

- `crates/decode/src/sequences.rs`: removed `if mode_byte & 0x03 != 0 { CorruptSequences }`. This reverses the fix hunk "Reject reserved bits (1:0)". The reserved bits are ignored again.
- `crates/decode/src/sequences.rs`: removed the three `acc > {LL,OF,ML}_MAX_ACCURACY_LOG` checks. This reverses the per-type accuracy_log hunks. Unused imports were dropped to keep the build warning-free.
- `crates/core/src/huffman/weights.rs`: removed both `accuracy_log > 6` checks. This reverses the Huffman weight FSE limit hunk.
- `crates/core/src/huffman/decode.rs`: removed both `bits_remaining() != 0` checks. This reverses the Huffman exact-consumption hunks.
- `crates/decode/src/exec.rs`: removed the `rev_reader.bits_remaining() != 0` check. This reverses the sequence bitstream exact-consumption hunk. The SIMD copies of this check do not exist in v0.8.1.

Not reverted: the Repeat_Mode check and the streaming FCS check.

Oracle tests that fail (`./check.sh`, 3 of 14):
- `reject_ll_accuracy_log_above_9`
- `reject_ml_accuracy_log_above_9`
- `reject_reserved_bits_in_mode_byte`

`cargo test -p zrip --test adversarial` also fails, and it is not an oracle test.
