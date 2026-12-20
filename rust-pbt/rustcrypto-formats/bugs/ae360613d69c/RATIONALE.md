# Rationale

Fix: (re-)added `Reader::read_value`, which consumes the EOC marker for indefinite-length values, and switched callers from `read_nested(header.length, ..)` to it.

In v0.3.2 the helper is `der/src/reader.rs::read_value`, used by `Decode::decode`, `Reader::sequence`, the custom-class macros and `Any`.

## Changed hunk
`der/src/reader.rs` `read_value`: removed the `sans_eoc()` length adjustment and the trailing `read_eoc()` for indefinite lengths. It now returns `reader.read_nested(header.length(), ..)`, which is the pre-fix behaviour: the nested reader gets the full length, EOC included, and nobody consumes the EOC.
This reverses the fix hunks in `reader.rs` (`read_value` with `sans_eoc` and `read_eoc`) and, through them, the call-site changes in `decode.rs`/`internal_macros.rs`, which all route through this one function.

## Failing oracle test
`cms_decode_signed_ber` (cms/tests/tests_from_pkcs7_crate.rs): parsing the nested indefinite-length `cms_ber.bin` fails.
