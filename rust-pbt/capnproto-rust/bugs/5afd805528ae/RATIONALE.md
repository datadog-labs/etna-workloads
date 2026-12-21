# Rationale

Changed: `tree/capnp/src/serialize.rs`, `compute_serialized_size_in_words()`.
Removed the `/ BYTES_PER_WORD` conversion, so it returns the byte count from
`compute_serialized_size()` (which has been in bytes since ReaderSegments moved to bytes).

Reverses the fix hunk that added `/ BYTES_PER_WORD` to the size computation. In the
current code the helper already sums bytes, so the word conversion lives in the public
function. Dropping it gives the same bogus unit mismatch (bytes reported as words).

Failing oracle test: `serialize::test::compute_serialized_size` (expected 7, now 56).
