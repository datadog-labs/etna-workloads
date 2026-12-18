# Rationale

Changed hunk: `tree/zlib-rs/src/deflate.rs`, `deflate()`, `BlockState::BlockDone` arm, `DeflateFlush::PartialFlush`.

Reverses the fix hunk that replaced `// zng_tr_align(s); todo!()` with `state.align();`.
In v0.6.10 the call is `state.bit_writer.align()`; restoring the pre-fix `todo!()` means
`PartialFlush` panics instead of emitting the empty static block, exactly as before the fix.

The other fix hunks (`align` itself, `STATIC_LTREE` import, `compress_with_flush` return code, test helpers)
are either already present in v0.6.10 as unused-in-this-path code or are test/return-value plumbing;
they were left alone to keep the change minimal.

Failing oracle test: `deflate::test::partial_flush` (panics with "not yet implemented").
