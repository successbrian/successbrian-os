# Regex-Edit Escape-Drift + primary_email Backfill Root Cause (Round 12, Sep 1)

Two durable, cross-cutting pitfalls discovered while adding company domains to
`filter-dedupe.py` `COMPANY_EMAIL` this session. Both bite ANY future session that
edits these scripts — not just Round 12.

## 1. `patch`-tool escape-drift silently doubles INTERIOR backslashes (not just the trailing quote)

The existing SKILL.md note warns that each `COMPANY_EMAIL`/`BAD_EMAIL` raw-string
fragment ends with `|"` (pipe + plain closing quote, NO backslash) and that `patch`
fires "Escape-drift detected" if you put a backslash before that quote. **That is
incomplete.** The `patch` tool can ALSO silently double every *interior* backslash
with no warning at all.

What happened: adding `@ottonova.de`/`@yodle.com` to `COMPANY_EMAIL` via `patch`
turned `r"@google\.com|..."` into `r"@google\\.com|..."` — every `\.` became `\\.`,
so a 5-backslash line became a 10-backslash line. The regex still *compiled* (raw
string), so no error, but it silently stopped matching `.edu`, `@ottonova.de`,
`@yodle.com`, etc. The diff *looked* plausible (backslashes are easy to miscount by
eye). Only a unit probe caught it.

## 2. The fix: unit-probe the regex, then rewrite from actual bytes (not another `patch` round-trip)

**Always verify regex behavior after editing, never trust the diff alone.** `exec`
just the regex block and assert against known must-match / must-not-match emails:

```python
src = open("scripts/filter-dedupe.py").read()
head = src.split("def clean_name")[0]      # everything before the first def
ns = {}
exec(head, ns)
CE = ns["COMPANY_EMAIL"]; BAD = ns["BAD_EMAIL"]
# must filter (company/institutional/role):
assert CE.search("andreas.katzig@ottonova.de") or BAD.search("andreas.katzig@ottonova.de")
assert CE.search("x@somecollege.edu")
# must keep (personal):
assert not CE.search("adam.burucs@gmail.com")
assert not CE.search("bharatkalluri@protonmail.com")
```

If it's broken, do NOT fix it with another `patch` (you'll just re-introduce the
escape-drift). Instead rewrite the block deterministically from the actual file
bytes — read the file, `re.search` the broken span, write back single-backslash
lines:

```python
import re
src = open("scripts/filter-dedupe.py").read()
correct = (
    '    r"@google\\.com|@sap\\.com|@ghost\\.org|@tryghost\\.com|@opensuse\\.org|"\n'
    '    r"\\.edu\\b|\\.gov\\b|\\.mil\\b|@users\\.noreply"\n'
    '    r"|@bytedance\\.com|@roserocket\\.com|@shopify\\.com"\n'
    '    r"|@ottonova\\.de|@yodle\\.com",\n'
)
# NOTE: the literal source above must end up with SINGLE backslashes in the file.
pattern = re.compile(
    r'    r"@google.*?opensuse.*?"\n'
    r'    r".*?edu.*?noreply"\n'
    r'    r"\|@bytedance.*?"\n'
    r'    r"\|@ottonova.*?",\n', re.DOTALL)
m = pattern.search(src); assert m, "broken block not found"
open("scripts/filter-dedupe.py", "w").write(src[:m.start()] + correct + src[m.end():])
```

Then re-run the unit probe to confirm. (The `\\.` in the Python source above is how
the single-backslash regex is written in a normal string literal — copy carefully.)

## 3. `insert-netnew.py` primary_email backfill is broken at the ROOT (missing 2nd commit)

`insert-netnew.py` sets `conn.autocommit = False`, inserts people+emails, calls
`conn.commit()` (persists inserts), then runs the backfill `UPDATE ... SET
primary_email = e.email`, then `conn.close()` **with no second `commit()`**. psycopg2
rolls back any uncommitted work on `close()`, so the backfill UPDATE is silently
lost EVERY run — yet the script prints "Backfilled primary_email for N prospects"
because it reads `cur.rowcount` before the rollback. Confirmed 5 sessions running.

**Permanent fix:** add a second `conn.commit()` after the backfill UPDATE (before
`conn.close()`). **Workaround until then:** run the backfill as a separate
auto-committing `psql -c` statement:

```sql
UPDATE people.people p
SET primary_email = e.email
FROM people.emails e
WHERE p.id = e.person_id
  AND p.source = 'blog-scout'
  AND p.id >= <first_inserted_id>
  AND p.primary_email IS NULL;
```

**Note on verification:** the fresh rows' `status` flips `new` → `enriched` within
minutes (the people_unified enrichment pipeline auto-consumes fresh rows), so do NOT
assert `status='new'` when verifying — assert on `primary_email IS NOT NULL`,
`tags='{blogger}'`, and non-empty name instead.
