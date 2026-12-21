# Rationale

Changed: `tree/avro/src/schema/record/field.rs`, `RecordField::parse`.

The fix (#479, "Stricter schema parsing") stopped parsing the whole field object as a
schema (`parser.parse_complex(field, ...)`). It parses only the field's `type` value
(`parser.parse(ty, ...)`). This hunk undoes that. The field object is again handed to
`parse_complex`, so `{"name": "x", "type": "enum", "symbols": [...]}` is accepted as an
inline enum definition. `type: "int"` and nested `type: {...}` still parse as before.

The `type` key is still required and is removed from `field` afterwards. This keeps the
rest of the function unchanged.

Not reverted (these only affect the old error text and custom attributes): the
`RecordSchemaParseLocation` enum, the old `get_field_custom_attributes` filtering, and the
error message changes.

Failing oracle test: `avro_rs_476_enum_cannot_be_directly_in_field`. It expects a
"There is no type called 'enum'" error, but parsing now succeeds, so `unwrap_err` panics.
