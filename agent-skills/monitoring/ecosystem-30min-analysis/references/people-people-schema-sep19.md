# people.people Schema — Sep 19 2026

Timestamp column verification session note.

## Key Finding

`people.people` uses `created_date` (timestamp without time zone), NOT `updated_at`.

Querying `MAX(updated_at)` returns: `ERROR: column "updated_at" does not exist` — silent failure if not checked.

Verified via `\d people.people` on Sep 19 13:32 CDT. Relevant timestamp columns:
- `created_date` — last insert time (use for DB write freshness)
- `msv_date` — MSV enrichment timestamp
- `maigret_date` — Maigret enrichment timestamp
- `searxng_date` — SearXNG enrichment timestamp
- `last_contact` — last contact timestamp

## Pattern

When checking people_unified write freshness: `SELECT MAX(created_date) FROM people.people;`

Do NOT assume `updated_at` exists — verify via `\d tablename` or `information_schema.columns` first.
