# Rationale

Changed hunk: `tree/src/rewrite.rs`, `unnest_json_calls`. The inner-function check `if !is_json_get(inner_func)` is back to the pre-fix `if !matches!(inner_func.func.name(), "json_get" | "json_as_text")`. This reverses the fix's second hunk, which restricted flattening to `json_get`. The first hunk (the `is_json_get` helper in `optimise_json_get_cast`) only changed how the name is matched, so I left it alone.

With the pre-fix check, `json_as_text(json_as_text(x,'a'),'b')` is flattened to `json_as_text(x,'a','b')`. That is wrong when the inner value is a JSON string that itself contains JSON.

Failing oracle tests: `test_json_as_text_nested_json_string` and `test_json_get_str_nested_json_string`.
Other tests also fail, including `test_plan_double_arrow_double_nested` and `test_plan_double_arrow_double_nested_cast`. They are the plan tests the fix changed.
