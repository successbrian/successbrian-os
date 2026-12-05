# SQLite → people_unified migration (YC founders pattern)

Migrating people data from a **SQLite** file (e.g. `ecosystem_central.db`) into
`people_unified.people` + `people.business_affiliations`. Distinct from the
PostgreSQL→PostgreSQL paths elsewhere in this skill: source is SQLite, and the
dedup key is LinkedIn URL (not name).

## Target schema mapping (people.people)

| YC/SQLite field          | people.people column |
|--------------------------|----------------------|
| full_name (split)        | first_name, last_name |
| title (e.g. "Founder/CEO") | occupation          |
| linkedin/twitter/bio/company | extra_data (jsonb)  |
| company_name             | people.business_affiliations (person_id → company_name, role) |
| (new)                    | source='yc_founder', sources=['yc_founder'], tags=['founder','yc'], status='new' |

`people.people` is 210M rows. Key columns: `first_name`, `last_name`, `source`
(text, snake_case), `sources` (text[]), `occupation`, `extra_data` (jsonb — but
note some existing rows hold SCALARS, not objects, so `extra_data->>'key'` can
throw "cannot call jsonb_object_keys on a scalar"), `tags` (text[]), `status`,
`city`, `country`, `primary_email`, `campaign_tag`.

`people.business_affiliations` = (person_id FK, company_name, jurisdiction,
role, company_number, raw_json jsonb, fetched_at). One row per founder→company.

## Name splitting
Split `full_name` on the LAST space: `parts[:-1]` → first_name, `parts[-1]` →
last_name. Handles "Mary Jane Smith" → ("Mary Jane", "Smith"), "Ryan
Sutton-Gee" → ("Ryan", "Sutton-Gee"), single-word → (word, "").

## LinkedIn-based dedup (precise, not name-based)
Only ~8k of 210M `people.people` rows carry a LinkedIn URL, so dedup is fast:
1. Load `SELECT extra_data->>'linkedin_url' FROM people.people WHERE
   extra_data->>'linkedin_url' IS NOT NULL` into a Python set (~8k).
2. Normalize both sides: lowercase, strip `https://`/`http://`/`www.`, strip
   trailing `/` → `linkedin.com/in/handle`.
3. Skip if normalized URL already in set; else insert and add to the set.

Founders WITHOUT a LinkedIn URL (rare, ~282 of 11,727) are inserted as-is —
name-only dedup against 210M common-name rows false-positives badly, so don't.

## Source convention
`source` values are snake_case tags: `fec_donor_2010`, `msv_relative`,
`people_discovery_swarm`, `yc_founder`. Put rich fields in `extra_data` jsonb
(linkedin_url, twitter_url, company_name, company_website, founder_title,
founder_bio, yc_user_id, yc_company_id). Use `tags` for discoverable state
(`['founder','yc']`).

## Working script
`yc_migrate_founders.py` (in the altair scripts dir) runs this end-to-end:
read SQLite via sqlite3, connect PG via psycopg2 `host=localhost
dbname=people_unified user=altair`, INSERT ... RETURNING id for the person, then
INSERT into business_affiliations. Result: 11,444 inserted, 283 dedup-skipped.

## State backfill (city + state from all_locations)

The migration itself only sets `city` + `country` — YC's detail page exposes
`city`/`country` but NOT `state`, so `state` is NULL after migration. Backfill
by parsing `yc_companies.all_locations` ("San Francisco, CA, USA"):

1. Split on `;` → take the first location (multi-HQ strings have `;` separators).
2. Split on `,` → parts; `city = parts[0]`.
3. If last part is `USA`/`US`/`UNITED STATES` AND second-to-last is a 2-letter
   alpha code → `state = that code` (US only).
4. Non-US ("London, England, United Kingdom") → `state` stays NULL.

`yc_backfill_state.py` reads all_locations from SQLite, joins founder→company via
`extra_data->>'yc_company_id'`, and UPDATEs `people.people SET state/city`.
Result: 0% → 72% state coverage (8,238 of 11,444 founders), city refined to
11,155 (97.5%). All states are valid 2-letter US codes.
