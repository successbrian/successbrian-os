# Health Scout — DB Insert Pitfalls

Hard-won psql insertion gotchas for the scout insert loop. Read before writing
the next `people.people` + `people.emails` insert helper.

## `RETURNING id` via `psql -t -A` returns TWO lines (Aug 17, 2026)

When `people.people.id` has a proper `nextval` DEFAULT (it does), an insert with
`RETURNING id` run through `psql -t -A -c` emits **two** lines:

```
237836690
INSERT 0 1
```

Line 1 is the id; line 2 is the `INSERT 0 1` command-status tag (which `-t`
does not suppress). If you do `int(out)` on the whole stdout you get
`ValueError` / "invalid literal", and — worse — if you catch the failure
silently, the person row is already committed but the email pairing is skipped.
This inflates the people-vs-emails gap and looks like a missing-email bug.

**Symptom:** people rows insert (count goes up) but `people.emails` count does
not, and no obvious error is printed.

**Correct parse — take the FIRST line only:**

```python
out = pg("INSERT INTO people.people (first_name,last_name,source,tags,status) "
         "VALUES (...) RETURNING id;")
pid = out.strip().splitlines()[0].strip()
assert pid.isdigit(), f"unexpected id output: {out!r}"
```

**Alternative (name lookup) — but only with the source filter, and only when
names are unique in the batch:**
```sql
SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln'
  AND source='health-scout' ORDER BY id DESC LIMIT 1;
```
Do NOT rely on name lookup when a single author contributes two commits under
two different emails (the same name maps to two people rows) — pair by email
identity instead.

## Recovery when emails were already skipped

If a buggy helper committed people but skipped emails, you can recover WITHOUT
re-running the harvest: the new people IDs are sequential and were inserted in
the exact order the leads were produced. Re-derive the same ordered net-new
lead list (parse → dedup by lowercased email → normalize name → drop emails
already in `people.emails`), then pair lead[i] with `base_id + i`.

Key rules that make this deterministic:
- **Dedup by lowercased email** (never by name) — the skill's standing rule.
- Normalize name identically to the harvest script (strip `(...)`, `|`, `[...]`,
  degree suffixes, honorific prefixes) so the ordering matches.
- Recompute `existing` from the CURRENT `people.emails` (post-insert state),
  so `net_new` reflects the pre-insert set — not the live set.

## Dedup by email, not name (standing rule)

`people.emails` has NO unique constraint on `email`; `ON CONFLICT DO NOTHING`
there is a no-op. Pre-query:
```sql
SELECT DISTINCT lower(email) FROM people.emails;
```
and skip any lead whose email already appears (any source, not just health-scout).
