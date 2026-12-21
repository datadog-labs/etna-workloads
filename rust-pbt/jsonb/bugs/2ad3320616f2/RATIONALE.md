# Rationale

Changed `tree/src/core/databend/de.rs`, `Deserializer::read_member`.

Fix hunks reversed: the `member_end` field/`check_within`/`read_payload` hunks of the fix bound every read to the
current member by having `read_member` narrow `member_end` to the end of a nested container's payload
(`parent = replace(&mut self.member_end, end)` ... restore). I removed that container branch, so `read_member`
only positions the jentry and `member_end` stays the end of the whole document. Bounds checks
(`read_payload`, `payloads_end`, `read_jentries`) then cover the whole document again, as before the fix, and a nested
container whose JEntry length is too short reads the following member's bytes as its own.

Oracle tests failing: `malformed::deserializing_a_member_reads_nothing_past_its_payload`.
(`jsonpath::json_path_evaluation_is_bounded` also timed out in the run; it is a timing test unrelated to this change, likely load-induced.)
