# Business Credit Scout — Aug 30 Cycle Reference

## Session outcome

- **7 valid prospects inserted** (6 enriched, 1 new) from Show HN + GitHub commit extraction.
- **1 brand handle filtered out** ("FounderBoosterhq Founderbooster" → marked `brand_name`).
- Phase 1 HN comment phrase search: **0 new** (38% dupes confirmed — still saturated).
- Phase 2 Show HN + GitHub: **7 new** in 24 author checks.

## Key technical lesson: BRAND_WORDS filter

GitHub commit author names for HN founder accounts often contain brand/product names,
NOT personal names. Example:

```
founderbooster (GitHub user)
  → git commit author name: "Founder Booster" (brand, not a person)
  → email: founderboosterhq@gmail.com
  → derived name: "Founderboosterhq Founderbooster" (WRONG — brand handle)
```

The fix: `BRAND_WORDS` set blocks handle fragments, startup suffixes, and brand words
in last-resort name derivation:

```python
BRAND_WORDS = {
    'founder','booster','hq','tech','labs','studios','ventures','startup',
    'saas','saastr','capital','solutions','systems','digital','creative',
    'media','group','inc','llc','ventures','works','studio','hub',
    'co','company','business',
}
```

Apply `not any(bw in p for bw in BRAND_WORDS)` to:
1. Email local-part words in last-resort name derivation
2. HN author handle words in last-resort surname derivation
3. Domain words in last-resort surname derivation

Also cap first-name length at 10 chars in last-resort derivation:
```python
and len(p) <= 10  # reject elongated handles like "founderboosterhq"
```

## Key technical lesson: gh_commit_email return signature

`gh_commit_email()` returns exactly 3 values: `(name, email, rate_limited)`.
`name` is the raw git commit author name — it may be None or a real name or a
brand handle. The caller is responsible for parsing it, NOT the function.

**Bug pattern (what NOT to do):**
```python
# WRONG — if name parses as valid first+last, only 2 values returned
fn, ln = gh_commit_email(author)   # ValueError if 3-tuple returned
name, email, rl = gh_commit_email(author)  # CORRECT: always 3
```

## Key technical lesson: regex double-escape

When patching Python regexes that contain `-` inside a character class,
use a single backslash: `r'[._\-+]'`. Patching the file can double-escape
the backslash if the patch tool re-serializes the string.

**Correct pattern (raw string, single backslash):**
```python
re.split(r'[._\-+]', local)   # ✅ correct
re.split(r'[._\\-+]', local)  # ❌ double-escaped — re.error: bad character range
```

All three patterns used in Phase 2 name derivation:
```python
re.split(r'[._\-+]', local)   # email local part separator
re.split(r'[-_]', author)      # HN handle separator
re.split(r'[.\-]', dom)        # domain part separator
```

## GitHub rate limit discipline

GitHub search/commits API: 10 requests/minute unauthenticated.
Space requests 7s apart: `time.sleep(7)`. MAX_CHECK=24 → ~168s runtime.
Set MAX_CHECK based on available time budget.

```python
MAX_CHECK = 24  # ~168s with 7s sleep, stays under 10 req/min (8.6/min)
```

If rate-limited (403), break immediately — further requests in the same minute
will all fail.

## Phase 2 workflow: Show HN → GitHub commit extraction

```
1. HN Algolia story search: "show hn" + founder/bootstrap/solo/business/startup/saas/funding/indie
2. Collect unique HN author handles (cap at MAX_CHECK)
3. For each author:
   a. GitHub commits API: GET /search/commits?q=author:{author}
      Header: Accept: application/vnd.github.cloak-preview+json
   b. Extract email from first valid commit (skip noreply, skip invalid)
   c. Check email not already in DB (indexed per-candidate query)
   d. Derive name: git author name → email local → HN handle → domain
   e. Reject brand handles via BRAND_WORDS
   f. INSERT person + email, tag ['show_hn', 'github_commit']
```

## HN comment phrase search: still effective but saturated

Phase 1 still finds 1 valid per ~45 hits checked (from "side project" phrase).
Best performers (Aug 29 validated):
- `"side project" "email"` — 150 hits, 1 valid (high volume, low yield)
- `"EIN" "business" "email"` — 12 hits, some valid
- `"indie founder" "email"` — 4 hits, high quality

Run Phase 1 first (fast, ~40s), then Phase 2 to fill remaining quota.

## DB verification

```sql
-- Check recent inserts
SELECT p.id, p.first_name, p.last_name, e.email, p.status, p.tags
FROM people.people p JOIN people.emails e ON p.id=e.person_id
WHERE p.source='credit-scout' ORDER BY p.id DESC LIMIT 10;

-- Summary counts
SELECT status, COUNT(*) FROM people.people WHERE source='credit-scout' GROUP BY status;
```

## brand_name status for brand-handle rows

If a row slips through with a brand handle as name (FK prevents DELETE):
```sql
UPDATE people.people
SET status='brand_name', tags=array_cat(tags, ARRAY['brand_handle'])
WHERE id=<row_id>;
```
This excludes the row from the enrichment pipeline.
