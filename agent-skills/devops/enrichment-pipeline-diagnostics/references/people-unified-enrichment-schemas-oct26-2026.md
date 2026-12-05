# People Unified — Enrichment Table Schemas (Oct 26 2026)

## Verification

Verified live via `SELECT column_name, data_type FROM information_schema.columns` queries on `people_unified` database.

## Schema Reality

### `people_unified.public.people_people` (47 rows)
**PK:** `id` (integer, serial)
**Columns:** first_name, last_name, full_name, city, state, created_at
**Enrichment fields stored in SEPARATE tables, NOT direct columns.**

### Separate Enrichment Tables

**`people_emails`** (53 rows)
| Column | Type |
|--------|------|
| id | integer |
| person_id | integer (FK → people_people.id) |
| email | varchar |
| email_type | varchar |

**`people_occupations`** (47 rows)
| Column | Type |
|--------|------|
| id | integer |
| person_id | integer (FK → people_people.id) |
| occupation | text |
| inferred | boolean |
| created_at | timestamp |

**`phones`** (**0 rows** — EMPTY)
| Column | Type |
|--------|------|
| id | integer |
| person_id | integer (FK) |
| phone | text |
| phone_type | text |
| last_tried | timestamp |
| created_at | timestamp |
| source | text |

**`addresses`** (**0 rows** — EMPTY)
| Column | Type |
|--------|------|
| id | integer |
| person_id | integer (FK) |
| street | text |
| city | text |
| state | text |
| zip | text |
| country | text |
| address_type | text |
| created_at | timestamp |

## Enrichment State Summary

| Person | Email | Phone | Address | Occupation | Complete? |
|--------|-------|-------|---------|------------|-----------|
| 47 total | 47 (100%) | 0 (0%) | 0 (0%) | 47 (100%) | 0 (0%) |
| Quality pass rate: 0% (no one has phone+address) |

## Key Finding

**phones and addresses tables are completely empty** — no enrichment run has EVER populated them. This is not a source availability issue alone; the tables were never written to. The enrichment pipeline has 100% email/occupation coverage but 0% phone/address coverage because those tables have no data.

**Implication for enrichment scripts:** If the enrichment process is supposed to add phone/address data, it must INSERT INTO `phones` and `addresses` tables (not update `people_people` directly). Scripts that look for `phone` or `address` columns on `people_people` will find nothing — those columns don't exist.

## Source

Live SQL queries verified Oct 26 2026. verification=direct_query
