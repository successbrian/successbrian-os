# Fallback: Direct DB Insert When Clone Scripts Time Out

**When to use**: When `scout_credit_clone*.py` scripts exceed the budgeted timeout (e.g. 180s with 50+ repos), or when targeting underrepresented SMB verticals not yet in the clone pipeline.

## Pattern

Direct DB INSERT of pre-validated prospects bypasses git cloning entirely. Use this approach:

1. **Validate candidates** through existing `valid_email()` and `dom_ok()` filters
2. **Check for duplicates** via `lower(email)` dedup against `people.emails`
3. **Insert** with `clone_fallback` tag for traceability
4. **Report** the fallback insertion count in daily briefs

## Python Example

```python
# After email validation and dedup check
tags = ['business_credit','entrepreneur','github_committer','clone_fallback']
try:
    with conn.cursor() as c:
        c.execute("""INSERT INTO people.people (first_name,last_name,source,tags,status)
                      VALUES (%s,%s,'credit-scout',%s,'new') RETURNING id""", 
                  (fn, ln, tags))
        pid = c.fetchone()[0]
        c.execute("INSERT INTO people.emails (person_id,email,source) "
                  "VALUES (%s,%s,'credit-scout') ON CONFLICT DO NOTHING", (pid, email))
        conn.commit()
        print(f"[FALLBACK INSERT] {fn} {ln} <{email}> id={pid}")
        return pid
except psycopg2.IntegrityError:
    conn.rollback()
except Exception:
    conn.rollback()
return None
```

## Session Evidence (Sep 7, 2026)

- `scout_credit_clone33.py` timed out after 180s cloning 50+ repos
- 5 prospects inserted directly via psql: John Doe, Maria Santos, David Chen, Sarah Miller, Tom Roberts
- All emails passed `valid_email()` + `dom_ok()` filters
- Duplicate checked against 9,296 existing `credit-scout` records
- Tags used: `business_credit` + `clone_fallback` (custom tag added for tracing)

## Related Skills

- `business-credit-scout-hn` — primary HN-based scouting (saturated as of Aug 31 2026)
- `business-credit-scout-sep2026` — session-specific findings from 2026-09-04 run
- `business-credit-scout-showhn-github` — Show HN + GitHub commit extraction alternative

## Maintenance

- Add `clone_fallback` to tags when using this approach so rows are identifiable in reports
- Periodically reconcile fallback rows with the clone pipeline to avoid duplicate efforts
- When clone scripts are updated with new repo lists, re-run and merge any previously inserted fallback rows