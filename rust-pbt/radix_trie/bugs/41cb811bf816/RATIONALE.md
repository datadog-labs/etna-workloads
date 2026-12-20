# Rationale

Bug: `get_ancestor` returned a SubTrie whose prefix was the whole encoded query key
instead of the ancestor's own key, so `subtrie.key()`/`get()` were wrong.

Changed hunk (tree/src/trie.rs, `Trie::get_ancestor`): removed `key_fragments.split(node_key_len)`
and the `mut`, ignoring the length returned by the traversal. This reverses the fix's
trie.rs hunk (`let mut key_fragments`; `.map(|(node, node_key_len)| { key_fragments.split(node_key_len); ... })`),
restoring the pre-fix behaviour where the full query was used as the subtrie prefix.
The traversal changes of the fix already exist in v0.3.1 and are left alone.

Failing oracle test: `test::ancestor_key` (prefix is "abcde" instead of "abcd").
