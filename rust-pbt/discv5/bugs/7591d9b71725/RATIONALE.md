# Rationale

## Changed hunk: `KBucket::remove` in `tree/src/kbucket/bucket.rs`
Reverses the fix hunk in `remove` that added
`self.update_first_connected_pos_for_removal(position);` after `self.nodes.remove(position)`.
In v0.12.0 that call is present (the helper already exists and is still used in `update`'s
filter-failure path), so I deleted only that call. `remove` again leaves `first_connected_pos`
stale, which is the pre-fix bug. The `apply_pending()` call that v0.12.0 added is untouched.

Other fix hunks (the `get(&self)` signature change, the test helpers) are not bug-related, or are tests, so I left them alone.

## Oracle tests that fail
`kbucket::bucket::tests::random_actions_with_filtering` fails, with `check_invariants` reporting
`first_connected_pos` Some(0) vs None. The shrunk case is Insert(connected node), then Remove.
The other 121 tests pass.
