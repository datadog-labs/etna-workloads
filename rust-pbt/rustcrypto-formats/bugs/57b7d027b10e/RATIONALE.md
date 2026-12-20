# Rationale

Fix: serdect serialised binary output via `serialize_bytes` (shared `common::serialize_hex_*_or_bin`) instead of a serde tuple (arrays) / sequence (slices).

Changed (tree/serdect/src):
- `array.rs` `serialize_hex_lower_or_bin` / `serialize_hex_upper_or_bin`: reverted to the pre-fix binary branch, `serialize_tuple(len)` + `serialize_element` per byte (reverses the hunks replacing it with `common::serialize_hex_*_or_bin`).
- `slice.rs` same two functions: reverted to `value.as_ref().serialize(serializer)` (a seq of u8), reversing the matching slice hunks.
- Imports adjusted accordingly (`SerializeTuple`, `Serialize`).

Binary formats then emit per-element sequences rather than byte strings (CBOR 0x90 array instead of 0x50 bytes, no packing in msgpack), and byte-string deserialisers reject them.

Oracle tests failing (check.sh run): `serdect --test cbor` and `serdect --test messagepack` (serialize_array, serialize_slice, deserialize_*, round_trip_*). `x509-cert --test builder` also reported a failure, not analysed.
