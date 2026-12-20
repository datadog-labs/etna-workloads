# Rationale

In 1.1.1 the all-year DST detection (`Dst::is_all_year`, `DstInfo::all_year`,
`in_dst`, `in_dst_utc`) is already present, so the offset lookups are correct.
I reversed the two hunks of the fix that make transition lookup aware of it,
in `crates/jiff-core/src/tz/posix.rs`:

- `TimeZone::previous_transition`: removed the `if dst_info.all_year { return None; }`
  early return, which reverses fix hunk 2.
- `TimeZone::next_transition`: removed the same early return, which reverses
  fix hunk 3.

Without them, permanent-DST zones such as `XXX3EDT4,0/0,J365/23` report
spurious transitions, because the `start` and `end` of a permanent-DST rule
are treated as real transitions. This is the pre-fix behaviour.

I didn't change fix hunk 1 (`to_ambiguous_timestamp`). 1.1.1 handles that case
through `in_dst_utc`, which has no separate pre-fix form.

Failing oracle test: `tz::posix::tests::all_year_dst` (jiff-core), which
panicked at the `previous_transition(ts).is_none()` assertion. I didn't check
whether `all_year_dst_near_miss` still passes. It shouldn't be affected,
because those specs aren't all-year.
