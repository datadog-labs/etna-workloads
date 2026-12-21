# Rationale

Changed: `tree/shardtree/src/lib.rs`. I removed the `Hashable::combine_pairs` override from
`impl Hashable for LevelShifter`.

This reverses the fix hunk in `shardtree/src/lib.rs` that added that override. Without it,
`LevelShifter` uses the default `combine_pairs`. The default calls `LevelShifter::combine` once per
pair, so a batch implementation of the wrapped type is never reached through the wrapper. That is
the bug the fix describes.

The `Option<H>` forwarding already exists in shardtree-v0.8.2 (`incrementalmerkletree/src/testing.rs`).
I left it unchanged, so the other oracle test, `option_forwards_combine_pairs_for_pairs_of_present_nodes`,
is not expected to fail.

Expected failing oracle tests: `level_shifter_forwards_combine_pairs_at_the_shifted_level`. The default
calls `BatchOnly::combine`, which panics.
