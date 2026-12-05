# Timezone Offset Format Pitfall in Entry Validation (Sep 18, 2026)

## Problem

When building a Python regex to validate summary-log entries including the `parsed_at` value, PostgreSQL may return timezone offsets in `-05` format (no colon), e.g. `2026-09-18 18:38:38.961844-05`. A regex pattern like:

```python
r'[\d.\-T:]+(?:[+-]\d{2}:\d{2})?'
```

will **silently reject** this because `(?:[+-]\d{2}:\d{2})?` requires a colon in the offset (`+05:00` format). Python returns no match — not a syntax error — and retrying with different escaping keeps failing.

## Fix

Use structural keyword validation instead of a comprehensive regex:

```python
errors = []
if not re.match(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [A-Z]{2,5}$', ts):
    errors.append("bad timestamp")
if "Backfill complete." not in entry:
    errors.append("missing 'Backfill complete.'")
if "Exit code 0." not in entry:
    errors.append("missing 'Exit code 0.'")
if "DB verity: 0 unindexed" not in entry:
    errors.append("missing DB verity")
if not re.search(r'parsed_at \d+\|', entry):
    errors.append("missing 'parsed_at N|'")
if "within 5 min." not in entry:
    errors.append("missing 'within 5 min.'")
```

Or use a broad pattern for parsed_at: `r'.+\|.+'` instead of trying to match the exact timestamp format.

## Related

- See the `dealsdesk-canonical-hash` skill pitfall entry "Timezone offset format in parsed_at validation"
- Session: Sep 18 canonical hash backfill run (1 listing processed)
