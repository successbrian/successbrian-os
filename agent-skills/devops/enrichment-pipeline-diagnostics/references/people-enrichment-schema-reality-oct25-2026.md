# people.people — Definitive Schema (Oct 25 CDT)

## Live Table

- **Database**: `people_unified` (NOT `ecosystem_central`, NOT `public`)
- **Schema.Table**: `people.people` (47 rows in this DB, different from 211M-row `ecosystem_central.public.people`)
- **PK**: `id` (integer, serial)

### Columns (38 total)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | SERIAL PK |
| first_name | text | |
| last_name | text | |
| source | text | |
| sources | text[] | |
| city | text | |
| state | text | |
| country | text | |
| whatsapp | text | Phone field |
| primary_email | text | NOT `email` |
| lead_score | smallint | |
| msv_date | timestamp | |
| msv_result | text | |
| maigret_date | timestamp | |
| maigret_result | text | |
| searxng_date | timestamp | |
| searxng_result | text | |
| tags | text[] | |
| deceased | boolean | |
| birthdate | date | |
| extra_data | jsonb | |
| created_date | timestamp | NOT `updated_at` |
| last_contact | timestamp | |
| mlm_companies | text[] | |
| status | text | |
| occupation | text | |
| smoker | boolean | |
| diabetic | boolean | |
| weightloss | boolean | |
| pain | boolean | |
| interests | text[] | |
| last_processed_by | text | |
| enriched_at | timestamp with tz | |
| relationship_to_deceased | text | |
| vera_date | timestamp | |
| vera_result | text | |
| enrichment_state | text | none/full/email_only/msv_only/partial |
| msv_source | text | |
| msv_enriched_at | timestamp with tz | |
| msv_confidence | numeric(3,2) | |
| campaign_tag | text | |

### Key Facts
- **No `updated_at` column** — use `created_date` or `enriched_at` for temporal filters
- **No `email` column** — use `primary_email`
- **No `phone` column** — use `whatsapp`
- **No `address` column** — city/state/country are separate text fields
- **Enrichment state values**: `none`, `full`, `email_only`, `msv_only`, `partial`, empty/null

## Enrichment State Distribution (as of 2026-10-25)

| State | Count |
|-------|-------|
| empty/null | 209,344,553 |
| none | 1,630,653 |
| email_only | 128,714 |
| msv_only | 65,923 |
| partial | 11,243 |
| full | 152,380 |

## Missing Data

| Field | Null Count |
|-------|------------|
| primary_email | 1,630,653 |
| whatsapp | 1,834,417 |
| occupation | 1,576,757 |
| city+state+country (all null) | 537,375 |

## Queue Status

- **msv_queue**: EXISTS in ecosystem_central.public but EMPTY (no pending/queued work)
- **searxng_search_queue**: 1,022 pending (general searches, NOT people-specific)
- **msv_results**: EXISTS but EMPTY
- **enrichment_throughput_history**: EXISTS in people_unified.public (not writable by successbrian user — use ecosystem_central.successbrian_os instead)

## Pipeline Status: STALLED

Mavity MSV enrichment dates exist on records (2026-10-10) but enrichment_state was never updated. Records show `msv_enriched_at` timestamps but remain in `enrichment_state='none'`. Root cause unknown — requires investigation.

## Queries

```sql
-- Records needing enrichment
SELECT * FROM people.people WHERE enrichment_state = 'none';

-- Temporal filter (NO updated_at)
SELECT * FROM people.people WHERE created_date > now() - interval '24 hours';
SELECT * FROM people.people WHERE enriched_at > now() - interval '24 hours';

-- Enrichment state distribution
SELECT enrichment_state, COUNT(*) FROM people.people GROUP BY enrichment_state;
```
