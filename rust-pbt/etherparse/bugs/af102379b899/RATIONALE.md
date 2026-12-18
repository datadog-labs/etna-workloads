# Rationale

Changed: `tree/etherparse/src/transport/icmpv6_type.rs`, `Icmpv6Type::calc_checksum`.
`let msg_len = payload.len() + self.header_len();` became `let msg_len = payload.len();`.

This reverses the fix hunk in `icmp6.rs` that added `msg_len = payload.len() + Icmp6Header::SERIALIZED_SIZE`
for the pseudo-header length. Before the fix, the pseudo-header length omitted the 8-byte ICMPv6 header,
so checksums came out wrong. The same logic now lives in `Icmpv6Type::calc_checksum`.

Not reversed: the ICMPv4 hunk, which removed the IPv4 pseudo-header. In v0.21.1,
`Icmpv4Type::calc_checksum` takes no IP header, so the old behaviour can't be restored without an API change.

Failing oracle test: `verify_icmp6_checksum` (`transport::icmpv6::regression`). It got 54583 where it expected 54575.
`verify_icmp4_checksum` still passes.
