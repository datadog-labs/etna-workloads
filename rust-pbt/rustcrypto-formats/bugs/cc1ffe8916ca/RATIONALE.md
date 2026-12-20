# Rationale

Changed file: `tree/const-oid/src/encoder.rs` (the fix's `encoder.rs` hunks).

- `Encoder::arc`, `State::Body`: fix changed `{ nbytes = base128_len(arc); encode_base128(arc, nbytes) }` to `encode_base128(arc)`. Restored the pre-fix call (with `base128_len(arc) - 1`, since the length helper now returns the full length rather than length-1).
- `encode_base128`: fix replaced the recursive, one-byte-at-a-time encoder with a loop using `base128_byte`. Restored the old recursive `encode_base128(n, remaining_len)` that peels the high 7 bits with `split_hi_bits`.
- `split_hi_bits`: the fix removed it. Restored the old version, which miscomputes arcs with zero 7-bit groups (e.g. 60817410 = `9D 80 80 02`, and `0x3a00002`).

`base128_len`/`base128_byte` are kept because the `#[cfg(test)]` tests reference them. `base128_byte` is now unused in non-test builds.

Failing oracle tests: `from_bytes_oid_largearc_1` (arc 60817410 encodes wrongly) in `const-oid --test oid`. check.sh also reports `x509-cert --test builder` failing.
