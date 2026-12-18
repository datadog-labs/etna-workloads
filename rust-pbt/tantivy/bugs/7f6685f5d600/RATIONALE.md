# Rationale

In this 0.27.0 tree the fix was already mostly present: `BlockReader`/`DeltaReader` carry
`(OwnedBytes, first_ordinal)` and expose `take_first_ordinal()`, and `Dictionary` passes
`block_addr.first_ordinal`. The one place the bug lives is the consumer, so only that changed.

## `sstable/src/streamer.rs`, `Streamer::advance_delta_reader`
Reverses the `streamer.rs` hunk of fix.patch. Before the fix, `term_ord` was only
`previous + 1` (or 0), with no reset to the slice's first ordinal. I removed the
`take_first_ordinal()` match, so the ordinal counts `advance()` calls again. The other fix
hunks (block_reader, delta, dictionary) only supply the ordinals and are left in place,
since without the streamer consuming them they have no effect.

Effect: with an automaton that prunes blocks, `term_ord()` returns the position among
scanned blocks rather than the dictionary ordinal.

## Failing oracle test
`dictionary::tests::test_search_term_ord_is_the_dictionary_ordinal_not_a_scan_counter`
(fails under `./check.sh`).
