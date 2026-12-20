# Rationale

Fix (#625) removed decode-time rejection of out-of-order `SET OF` and instead sorts decoded elements.
In x509-cert/v0.3.2 (`der/src/asn1/set_of.rs`), `SetOf::decode_value` and `SetOfVec::decode_value` sort under DER rules via `der_sort`.

Changes:
- Added `validate(&[T])`, which checks adjacent elements with `check_der_ordering` and returns `ErrorKind::SetOrdering` if out of order. It reverses the fix's removal of decode-time ordering validation.
- `SetOf::decode_value` and `SetOfVec::decode_value` call `validate` instead of `der_sort`. These reverse the fix hunks that replaced the per-element ordering check with sort-after-decode.

Effect: out-of-order SET OF (e.g. the RDN in the tests) is rejected again when decoding DER.

Oracle tests that fail: `allow_out_of_order_setof`, `allow_out_of_order_setofvec`.
