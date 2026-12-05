# RETURNING id Multi-Line Output Pitfall

**Discovered:** 2026-08-11 during Nashville→Fresno search cycle

## Symptom
`INSERT ... RETURNING id` returns TWO lines:
```
235487285
INSERT 0 1
```

Feeding the raw string into a subsequent SQL statement as `person_id` causes:
```
ERROR: invalid input syntax for type integer: "235487285\nINSERT 0 1"
```

## Fix
Always extract the first non-empty line before reusing the returned ID:

```python
def first_line(s):
    if not s or s.startswith("ERROR"):
        return s
    lines = [l for l in s.split('\n') if l.strip()]
    return lines[0] if lines else s

person_id = first_line(pg(insert_sql)).strip()
```

## Why This Happens
psql with `-t -A` (tuples-only, unaligned) still prints the command completion tag (`INSERT 0 1`) on a separate line after the RETURNING value. This is standard psql behavior and affects all INSERT/UPDATE/DELETE with RETURNING.
