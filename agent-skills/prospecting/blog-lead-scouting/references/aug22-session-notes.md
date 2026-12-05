# Blog Scout — Aug 22 2026 Session Notes

## Repos scanned (fresh, untapped categories)
| Repo | Yield | Notes |
|------|-------|-------|
| umami-software/umami | GOLDMINE (67 net-new) | blog analytics, 349 authors at depth=200. Best single repo yet. |
| arp242/goatcounter | 2 | analytics, small core team |
| bludit/bludit | 2 | flat-file PHP CMS |
| GetSimpleCMS/GetSimpleCMS | 0 | bots/company at depth=200 |
| s9y/Serendipity | 6 | PHP blog engine, German pool |
| dotclear/dotclear | 0 | tiny core team |
| cobalt-org/cobalt.rs | 4 | Rust SSG |
| ClassicPress/ClassicPress | 0 | bot-dominated ("* Releases" accounts) |
| outline/outline | 0 | only 6 authors at depth=200 (squashed history) |
| buttondown/buttondown | BLOCKED | auth-gated clone |

Batch result: 188 qualified → 67 inserted → 64 net-new after cleanup. 100 email dupes + 21 name dupes skipped.

## Critical fixes (apply to all future runs)

### 1. Sequence-drift guard — use GREATEST, not setval-to-MAX
```sql
SELECT setval('people.people_id_seq',
  GREATEST((SELECT MAX(id) FROM people.people),
           (SELECT last_value FROM people.people_id_seq)));
```
`setval('people.people_id_seq', (SELECT MAX(id) FROM people.people), true)` moves the
sequence BACKWARD under concurrent msv_relative swarm load → `UniqueViolation: duplicate key
value violates unique constraint "people_new_pkey"`. The `id` column has a `nextval(...)`
DEFAULT (confirmed), so setval is only needed to fix drift; use GREATEST to never go backward.

### 2. is_bad_name() must NOT be applied to split first/last tokens
`is_bad_name()` rejects single-word strings (its `" " not in n` guard). Applying it to
`first`/`last` (which are always single tokens) rejects EVERYTHING → qualified=0.
Only apply it to the FULL name. Validate tokens with: no space, no digit, len>=2.

### 3. New domains to block in COMPANY_DOMAIN
siemens.com, git.wordpress.org, classicpress.net (bot "Releases"/"ClassyBot" accounts),
*.edu.cn, *.university, *.edu.co. Add a "Releases" suffix to JUNK_FULLNAME / bot filter
(e.g. name endswith "Releases" → skip).

### 4. Inserted people get tasks_person_id_fkey instantly
The enrichment swarm creates `tasks` rows referencing new person_ids within seconds.
Deleting a just-inserted person FAILS with FK violation on `tasks_person_id_fkey`.
If you must remove a bad insert, delete from `people.emails` first, then check
`tasks` references before deleting the person.

## Next targets (unscanned, likely high yield)
- More analytics: plausible/analytics done; try fathom-adjacent OSS, Ackee done, umami done, goatcounter done.
- Newsletter: buttondown (auth-gated — try mirror), mailcoach/keila (retry clone), postal done.
- RSS: Tiny Tiny RSS (self-hosted git), NewsBlur done.
- More SSG: elder.js, scu11y (Angular), Cobalt done.
- Commenting: Isso/Commento done, Remark42 auth-gated.
