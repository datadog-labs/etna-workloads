# Rationale

Changes (all in `tree/lexpr/src`):

1. `print.rs`, `ESCAPE` table row 7: byte 0x7F is no longer marked `UU`. Reverses the fix hunk that added `UU` at 0x7F, so DEL is printed raw instead of escaped.
2. `print.rs`, `write_elisp_char_escape`: `HEX_DIGITS` back to lowercase `0123456789abcdef`. Reverses the fix's switch to `ABCDEF` for the Elisp `\u00NN` escape (pre-fix code used serde-json's lowercase digits).
3. `parse/read.rs`, `parse_r6rs_escape`: removed the `b'|' => scratch.push(b'|')` arm, so an escaped pipe is rejected again (reverses the fix's added arm).

The enum/table/`StringSyntax` refactors of the fix already exist in v0.1.3, so only these behavioural pieces were reverted.

Failing oracle test: `test_strings_elisp` (print-parse integration test; expects `"\u0001\u0002\u0003\u007F"`). The lib test `parse::tests` for strings (escaped pipe check) also fails, but it is not the named oracle (the lib-level `test_strings_elisp` there still passes).
