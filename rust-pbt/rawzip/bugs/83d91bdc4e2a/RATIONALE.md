# Rationale

Fix: "Trim trailing slash in writer after normalization". Bug: the writer stripped
trailing `/` from the raw name *before* normalization, so names like `dir\` or
`a/b/../` (which normalize to `dir/` / `a/`) still produced directory entries
from `new_file`.

## Changed hunks
- `src/writer.rs`, `with_resolved_entry_path` (Conformant arm): reverses the fix's
  writer.rs hunk. Restores the old order: `trim_end_matches('/')` on the raw
  input, then `ZipFilePath::from_str`. Normalization can then reintroduce a trailing slash.
- `src/path.rs`: removes `trim_trailing_slash` (reverses the path.rs hunk that added
  it) and restores `impl ZipFilePath<NormalizedPath<'_>>`. The helper would be
  unused after the writer change.

## Failing oracle test
- `writer::tests::test_new_file_never_produces_directory_name` (`dir\` gives `dir/`).
