# Rationale

Changed `update_value` in `tree/src/kbucket/bucket.rs` (filter-failure branch).

Fix hunk reversed: the fix replaced the stray `self.nodes.remove(pos)` with an update of
`first_connected_pos`. In v0.12.0 that update is the helper call
`update_first_connected_pos_for_removal(pos)`. I removed this call and restored the original
`self.nodes.remove(pos);`. The node was already removed above, so this second remove drops a
neighbouring node, and `first_connected_pos` is left stale. This is the pre-fix behaviour.

Failing oracle test: `kbucket::bucket::tests::bucket_update_value_with_filtering`.
`random_actions_with_filtering` and `discv5::test::test_findnode_query` also fail.
