# Rationale

Fix hunk reversed: `validate_padding` -> `validate_last_block`, which generalized the
last-block round-trip check to unpadded variants. The old function began with
`if !T::PADDED || ... { return Ok(()) }`, i.e. it skipped validation for unpadded alphabets.

Change (base64ct/src/encoding.rs, `validate_last_block`): early return restored to
`if !T::PADDED || (encoded.is_empty() && decoded.is_empty())`. Unpadded decoding
(e.g. `Base64Unpadded::decode("Mi")`) again accepts non-canonical trailing bits.

Failing oracle tests: `unpadded::reject_non_canonical_encoding` (tests/standard.rs) and
`reject_non_canonical_encoding` (tests/pbkdf2.rs).
