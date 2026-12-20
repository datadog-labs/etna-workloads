# Rationale

Changed: `tree/src/gz/mod.rs`, `read_to_nul`: on EOF (`None`) it now returns `Ok(())` instead of `Err(UnexpectedEof)`.

Reverses the fix hunk that replaced the old `for byte in r.bytes() { ... if byte == 0 { break } }` loops (which treated EOF as the end of the filename/comment) with `read_to_nul`, which reports `UnexpectedEof` so `write::GzDecoder::write` can wait for more data. With the old behaviour, a filename/comment cut off at a buffer boundary yields a "complete" header missing data. The rest of the field is then fed to the deflate decoder, which causes the garbage/panic described in the commit message.

Oracle tests that fail: `decode_writer_partial_header_filename`, `decode_writer_partial_header_comment`.
