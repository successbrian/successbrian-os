# people_people Schema (verified Nov 1 2026)

## Location
`public.people_people` — NOT `people_unified.people`, NOT `public.people`, NOT `altair.people`

## Columns (full verified list)
| Column | Type | Notes |
|--------|------|-------|
| person_id | UUID | Primary key |
| organization_id | text | |
| first_name | text | |
| last_name | text | |
| handle_or_nickname | text | |
| email | text | |
| phone | text | |
| is_primary_contact | boolean | |
| notes | text | |
| created_at | timestamp with timezone | default now() |
| occupation | text | |

## What does NOT exist
- NO `address` column — any enrichment query checking `address IS NULL` will FAIL
- NO `enrichment_state` column — cannot query `WHERE enrichment_state = 'none'`
- NO `source` column
- NO `id` column — always use `person_id` for the UUID PK
- NO `updated_at` column — cannot filter by recent updates

## V4 Pro Availability (Nov 1 2026)
Check: `SELECT available, usd FROM successbrian_os.v4pro_balance_history ORDER BY checked_at DESC LIMIT 1;`
- If available=true: use deepseek-v4-pro for enrichment reasoning
- If available=false (or row missing): use Ollama qwen2.5:7b
- Ollama CANNOT produce phone numbers — only emails and occupations work
- No viable alternative for phone enrichment without V4 Pro credits

## msv_queue (Nov 1 2026)
`public.msv_queue` does NOT exist. Available enrichment tables:
- `enrichment_throughput_history` — log enrichment runs
- `msv_spotchecks` — spot check results
- `people_vendor_enrichment` — vendor enrichment output
- `raw_dump_enrichment_queue` — raw queue data

Any query against `msv_queue` will error: "relation does not exist"

## Quality Gate
- 36 records total: 100% email, 100% occupation, 22.2% phone (8/36)
- Phone completeness is the blocker
- No viable phone enrichment path without V4 Pro credits or gamma_fleet permission