# Rationale

Changed: `tree/src/common.rs`, `return_type_check` (line 57).
Condition `returns_dictionary::<R>(first)` (i.e. `R::ACCEPT_DICT_RETURN && first is dictionary`)
was reverted to the pre-fix `dict_key_type(first).is_some() && !value_type.is_primitive()`.
This reverses the fix hunk that made `return_type_check` consult `R::ACCEPT_DICT_RETURN`.
`json_get_array` (List value type, ACCEPT_DICT_RETURN=false) again declares
`Dictionary(Int64, List)` while the array paths return a plain List, so DataFusion rejects it.

Oracle tests expected to fail: `test_dict_get_array`, `test_json_get_array_all_datatypes`.
