# Rationale

Fix: "der: allow `SetOf*` duplicates" removed duplicate rejection (`ErrorKind::SetDuplicate`) in `der/src/asn1/set_of.rs`.
In v0.3.2 the `check_duplicate` calls in `insert` were already gone, and `der_sort` was rewritten
to use `sort_unstable_by`. The bug is re-expressed in the two remaining places:

1. `check_der_ordering`: reverses the hunk changing `Less => Ok, Equal => Err(SetDuplicate)` to
   `Less | Equal => Ok`. Equal items again produce `SetDuplicate` (affects `insert_ordered`, decode).
2. `der_sort`: reverses the hunk changing `Equal => return Err(SetDuplicate)` to `Less | Equal => break`.
   The sort comparator now records `SetDuplicate` on the first `Equal` comparison, so
   `insert`, `try_from(Vec/array)`, `extend`, etc. reject duplicates again.

Oracle tests expected to fail: `setof_insert_duplicate`, `setofvec_tryfrom_vec_allow_duplicates`.
