# psql -tAc DML command-tag gotcha (bit Sep 2026)

`psql -tAc "UPDATE ... RETURNING id;"` returns the literal string `UPDATE 0` — NOT empty —
when 0 rows match. The `-t` (tuples-only) flag suppresses SELECT headers/rows but does NOT
suppress the DML command tag (`UPDATE 0`, `INSERT 0 1`, `DELETE 0`).

## Symptom

```bash
X=$(psql -tAc "UPDATE t SET ... WHERE ... RETURNING id;" 2>/dev/null)
[ -n "$X" ] && echo "matched"   # fires even when 0 rows matched, because X="UPDATE 0"
```

## Why

- `SELECT` with 0 rows → empty stdout under `-tA` (correct).
- `UPDATE`/`INSERT`/`DELETE` → always print the command tag even with `-t`, because `-t` only
  affects query-result formatting, not the command-status line.

## Fix — require an actual returned value, not just "non-empty"

```bash
if [[ "$X" =~ ^[0-9]+$ ]]; then echo "actually returned id $X"; fi
```

Or run a separate `SELECT` after the write to confirm state.

Concrete failure: a 28-day watch script echoed "CONFIRMED resolved" because `X="UPDATE 0"` was
truthy even though `watch_until` was 28 days in the future — a false positive that (silently)
didn't actually resolve anything. The numeric-regex guard fixed it.
