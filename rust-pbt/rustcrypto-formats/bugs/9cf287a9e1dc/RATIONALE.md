# Rationale

Changed `tree/base64ct/src/encoder.rs`, `LineWrapper::insert_newlines`:
`if buffer_len <= self.remaining` -> `if buffer_len < self.remaining`.

This reverses the fix hunk `-if buffer_len < self.remaining / +if buffer_len <= self.remaining`.
When the output exactly fills the current line, the pre-fix code takes the newline-insertion
path and emits a trailing newline even though no more data follows; the fix keeps the
cursor in-line in that case. The debug_assert relaxation (`<= 4`) was left in place; it
is only an assertion and does not affect release behaviour.

Oracle test failing: `no_trailing_newline_when_aligned` (base64ct encoder test); other
dependants (pem encode tests, etc.) also fail.
