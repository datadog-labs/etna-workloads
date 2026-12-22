# Rationale

In v0.8.1 the fix was already present in `clamp_params_to_src_size` and `level_params_for_size`. The constants `HASH_LOG_MIN/MAX` are kept because `context.rs` uses them.

1. `crates/encode/src/lib.rs`, `clamp_params_to_src_size`. This reverses the fix hunk of the same name. I removed the up-front `clamp(HASH_LOG_MIN, HASH_LOG_MAX)` on `hash_log` and `chain_log`. I also removed the `.max(HASH_LOG_MIN)` after `.min(src_log)`. Caller-supplied `LevelParams` through `compress_with_params` are no longer clamped, so `hash_log = 0` or `40` reaches the encoder.
2. `crates/encode/src/strategy.rs`, `level_params_for_size`. This reverses the fix hunk of the same name. I removed the same clamp and the same `.max(HASH_LOG_MIN)`, which restores the pre-fix computation.

## Oracle tests that fail
- `compress_with_params_clamps_degenerate_hash_log` fails.
- `compress_with_params_clamps_excessive_hash_log` still passes. The small input caps `hash_log` at `src_log` anyway.
