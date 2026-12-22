# Rationale

Fix: harden zip64 probing so a locator-shaped false positive falls back to the classic EOCD.
Pre-fix: any parseable record was accepted (no consistency check) and a failed parse/read was propagated as an error.

Hunks (v0.5.3 equivalents):
1. `src/locator.rs::parse_zip64_candidate`: removed size/end-offset/classic-field consistency checks (reverses the added `parse_zip64_candidate` checks); it only parses.
2. `src/locator.rs` slice path: when no candidate is found, propagate the zip64 record parse error (reverses `Zip64EndOfCentralDirectoryRecord::parse(zip64_eocd)?` -> fallback).
3. `src/locator/reader.rs`: removed the `UnexpectedEof` -> classic fallback arm when fetching the candidate (now any read error is returned), and propagate the parse error when no shifted candidate exists (reverses the `Err(e) => return Err(...)` parse handling).

Oracle tests failing: locator_shaped_comment_on_65535_entry_classic_zip_is_not_zip64,
locator_shaped_trailing_bytes_do_not_make_classic_zip_zip64,
out_of_range_zip64_candidate_falls_back_to_classic_reader,
unexpected_eof_while_fetching_zip64_candidate_falls_back_to_classic.
Collateral: some prelude tests and test_should_not_overflow_on_offsets also fail.
