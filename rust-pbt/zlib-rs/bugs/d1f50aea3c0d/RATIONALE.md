# Rationale

The fix made all allocators return null for zero-size requests (and `zfree_rust` ignore size 0). v0.6.10 already contained these guards (in `zlib-rs/src/allocate.rs`); I removed them:

- `zalloc_c` (unix): removed the `if size == 0 { return ptr; }` early return, so `posix_memalign` is called with size 0 (may return non-null). Reverses the fix's added check in `zalloc_c`.
- `zalloc_c_calloc`: removed the zero check, so `calloc` gets zero args. Reverses the fix's `zalloc_c_calloc` hunk.
- `zalloc_rust` / `zalloc_rust_calloc`: removed the `size == 0` null return, so a zero-size layout is passed to the allocator. Reverses those hunks.
- `zfree_rust`: removed the `size == 0` early return, matching the pre-fix free path.

The non-unix `zalloc_c` guard was left alone, since it isn't compiled here. The SAFETY comment/`unsafe` block parts of the fix are style-only and left as is.

Failing oracle test: `allocate::tests::test_allocate_zero_size` (fails at `zalloc_c(null, 1, 0).is_null()`).
