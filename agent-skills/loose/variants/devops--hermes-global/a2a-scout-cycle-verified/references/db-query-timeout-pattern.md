# DB Query Timeout Pattern (Aug 7 2026)

## Observed Behavior

Queries on `people_unified.people.people` with text-pattern filters exhibit
highly variable latency depending on the filter shape:

| Query Pattern | Observed Runtime | Result |
|--------------|------------------|--------|
| `SELECT count(*) FROM people_unified.people.pipelines` | seconds | ✅ fast |
| `SELECT count(*) FROM people_unified.people.events WHERE ...` | seconds | ✅ fast |
| `SELECT count(*) FROM people_unified.people.people WHERE state='CA' AND occupation ILIKE '%wellness%'` | ~256s | ⚠️ slow |
| `SELECT count(*) FROM people_unified.people.people WHERE state='CA' AND occupation ILIKE '%mlm%'` | ~180s | ⚠️ slow |
| `SELECT count(*) FROM people_unified.people.people WHERE state!='CA'` | >120s (timed out) | ❌ blocks cycle |

The `people` table is orders of magnitude larger than `pipelines` and `events`,
and text-pattern queries on `occupation` are especially slow.

## Root Cause Hypothesis

The `ILIKE '%term%'` pattern on a large text column cannot use standard B-tree
indexes efficiently. The `ILIKE ANY(ARRAY[...])` form compounds this by testing
multiple patterns per row. The planner likely falls back to a sequential scan.

## Workaround

1. **Run slow queries individually via background terminal** — `terminal(background=true)` with `process(action='poll')` avoids blocking the cycle on a single count.
2. **Use narrower wildcards when possible** — `ILIKE '%wellness%'` scans the full column; if the data uses a controlled vocabulary, exact-match or prefix-match is faster.
3. **Accept partial metrics** — If a wellness or MLM count exceeds the query budget, log it as `timeout` and continue the cycle. A stale count is better than a blocked cycle.
4. **Do not sequence >2 slow `people`-table queries in one terminal call** — Even with `timeout=120`, two 180s queries will exceed the limit. Split across separate background processes or separate cycles.

## Verified Connection

```python
import subprocess

def psql(query, db="people_unified", timeout=60):
    result = subprocess.run(
        ["psql", "-U", "successbrian", "-d", db, "-c", query],
        capture_output=True, text=True, timeout=timeout
    )
    return result.stdout.strip()
```

Direct `psql -U successbrian` over local socket works reliably. The previous
`sudo -u postgres psql` fails with peer auth.
