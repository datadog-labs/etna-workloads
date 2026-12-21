# Rationale

Fix hunks: `capnp::io::Read` was changed so `read` returns a count (Ok(0) = EOF) and the
default `read_exact` errors on a short read; `PackedRead` was converted from a custom
`read_exact` (which returned `Ok(())` on empty input) to `read`.
In v0.28.5 that conversion is already in place, so the pre-fix behaviour is restored in
`tree/capnp/src/serialize_packed.rs` by adding a `PackedRead::read_exact` override that
calls `read` once and discards the count. At EOF (`read` returns Ok(0)) it now returns
`Ok(())` instead of the "failed to fill the whole buffer" error — the old
`if size == 0 { return Ok(()); }` behaviour reversed by the fix's `return Ok(0)` + default
`read_exact`.

Failing oracle test: `serialize_packed::tests::premature_eof`.
