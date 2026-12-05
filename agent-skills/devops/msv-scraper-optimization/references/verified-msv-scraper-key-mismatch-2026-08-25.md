# Verified MSV Scraper `@id`/dict-key Mismatch — Root Cause of "0 new persons created" (Aug 25, 2026)

## Summary

The verified MSV scraper logged "🎯 Found N profiles" + "✅ Done — 0 new persons created" on
EVERY search for hours. The relative cascade fix (`_write_related_to` try/except) was deployed
but never fired. Root cause: a producer/consumer dict-key mismatch, not a DB problem.

## Root Cause

`fetch_msv_profiles()` in `/home/people_enricher/scrapers/msv/verified_msv_scraper.py` builds
each `scraped_profs` entry with keys:

```python
scraped_profs.append({
    'name': prof_name.lower(),   # lowercased
    'phones': phones,
    'emails': ems,
    'addresses': prof_addresses,
    'relatives': rels,
})
```

But `process_single_record()` reads DIFFERENT keys:

```python
profile_url = prof.get('@id', '')          # NEVER present -> ''
prof_name   = prof.get('name', '')
phones      = prof.get('telephone', [])     # key is 'phones', not 'telephone'
emails      = prof.get('email', [])         # key is 'emails', not 'email'
related     = prof.get('relatives', [])     # originally 'relatedTo' — also wrong
```

The killer is `@id`. Because it was never present, `profile_url` was always empty, and the
guard:

```python
if not profile_url or not prof_name:
    continue   # skips EVERY profile
```

skipped every single profile. Nothing was written — no phones, no emails, no relatives, no
new persons — while logs falsely showed "found 25 profiles".

## The raw JSON-LD structure (what actually comes off the page)

Verified against `https://www.menstoppingviolence.org/people/brian-stiller/`:

```
keys: @context, @type, @id, url, name, birthDate, HomeLocation, telephone, email, relatedTo
@id: https://www.menstoppingviolence.org/people/brian-stiller/pnrz516hk55fqw1lh8d5gi2g29a5e9v/
name: "Brian T Stiller"
telephone: ["3303120840", "3303438036"]
email: ["bstiller@yahoo.com", "bstiller@hotmail.com", "btstiller@gmail.com"]
relatedTo: [{"@type": "Person", "name": "Margaret Stiller"}, ...]
```

## Fix

Make `fetch_msv_profiles` store the RAW JSON-LD keys so producer and consumer match exactly:

```python
scraped_profs.append({
    '@id': person.get('@id', ''),          # the dedup key — required
    'name': person.get('name', ''),        # proper case, NOT .lower()
    'telephone': phones,
    'email': ems,
    'addresses': prof_addresses,
    'relatives': [r.get('name', r) if isinstance(r, dict) else r
                  for r in rels if isinstance(r, (dict, str))],  # name strings, not raw dicts
})
```

## Debugging lesson (generalize)

When a scraper/ETL pipeline logs "found N items but 0 processed/created" on every cycle, the
first thing to check is whether the **dict keys the producer builds** match the **keys the
consumer reads**. This class of bug is silent — no exception, no error log — because
`.get()` returns a default (`''` / `[]`) and the data just vanishes. Diff the two key sets
before touching any DB or transaction logic.

## Related

- `verified-msv-relative-cascade-bug-2026-08-25.md` — the *downstream* try/except bug this
  upstream key-mismatch masked.

## Follow-on discoveries (Aug 26, 2026) — the guard clause masked a STACK of bugs

Fixing the `@id` key mismatch un-masked THREE more latent bugs, all hidden behind the same
`if not profile_url: continue` guard. The write path had NEVER executed in production, so
every downstream bug sat dormant. This is the canonical "fix one bug, reveal three more"
case — when a guard clause skips an entire loop body, expect a stack of untested bugs behind
it. Work through them by restart + observe logs each time, not by reading code and assuming.

**Latent bug A — missing `conn` args on every write helper.** Once profiles stopped being
skipped, the loop reached the write calls and threw:
```
_find_or_create_profile() missing 1 required positional argument: 'source_person_id'
_write_person_phones() missing 1 required positional argument: 'phones'
_write_person_emails() missing 1 required positional argument: 'emails'   (also missing conn)
_write_related_to() missing conn
```
Every helper is defined as `(conn, ...)` but the calls passed only the non-conn args.
Fix: pass `conn` as the first arg to `_find_or_create_profile(conn, ...)`,
`_write_person_phones(conn, ...)`, `_write_person_emails(conn, ...)`, `_write_related_to(conn, ...)`.
The exception surfaced via `asyncio.gather(..., return_exceptions=True)` → "❌ Task N failed
with exception: ..." in the journal — grep for that string to catch this class of bug fast.

**Latent bug B — `_find_or_create_profile` SELECT-then-INSERT race.** It SELECTs
`people.verified_profile_map` by `profile_url`, and if absent INSERTs a new person + map row.
8 concurrent scrapers can both see "absent" and both INSERT, and the loser throws a
unique-violation (there's a UNIQUE index on `verified_profile_map(profile_url)`). Fix:
`INSERT ... ON CONFLICT (profile_url) DO NOTHING`; on `cur.rowcount == 0` (lost race),
`conn.rollback()` the orphan person row and re-SELECT the winner's `person_id`. The
`source_person_id` parameter is dead — accepted but never used in the function body.

**False alarm — "0 related" is correct dedup, not a bug.** `_write_related_to` returns the
count of NEW rows inserted, not total relatives present. After the first scrape of a profile
writes its relatives, every re-scrape of the same profile (the task queue re-seeds the same
names) correctly reports "0 related" because the pre-check + `ON CONFLICT DO NOTHING` skip
existing connections. Confirm with `SELECT COUNT(*) FROM people.personal_connections WHERE
source='msv_verified' AND person_id = <id>` — if relatives exist but the log says "0 related",
it's working as intended, not broken.
