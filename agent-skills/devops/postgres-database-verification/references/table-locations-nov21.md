# Table Locations — Verified 2026-11-21

## Ecosystem Central (ecosystem_central DB)
- `second_brain` → `altair.second_brain` (NOT `public.second_brain`)
- `knowledge_bridge` → `altair.knowledge_bridge` (columns: `sender,target,subject,body,urgency,read_at,created_at`)
- `enrichment_throughput_history` → `successbrian_os.enrichment_throughput_history` (columns: `id,checked_at,records_enriched,emails_added,phones_added,addresses_canonicalized,quality_pass_rate,missing_email,missing_phone,missing_address,missing_occupation,queue_depth,blockers,source`)
- `v4pro_balance_history` → `successbrian_os.v4pro_balance_history` (columns: `available,usd,checked_at`)
- `people_people` → `public.people_people` (columns: `person_id,organization_id,first_name,last_name,handle_or_nickname,email,phone,is_primary_contact,notes,created_at,occupation`)

## People Unified (people_unified DB)
- `msv_queue` → `public.msv_queue` (owned by gamma_fleet, permission denied for successbrian; columns: `id,person_id,first_name,last_name,city,state,priority,status,created_at,claimed_at,completed_at`)
- `msv_results` → `public.msv_results` (owned by gamma_fleet)
- `enrichment_throughput_history` → `public.enrichment_throughput_history` (exists as public table)

## Key Insight
There are MULTIPLE copies of `enrichment_throughput_history` and `knowledge_bridge` across databases. The `ecosystem_central` instance is the active one for altair sessions. The `second-brain` skill's instruction to always use `public.*` is WRONG — second_brain is in `altair` schema of `ecosystem_central`, not `public`.

## Verification Pattern
Before ANY query:
1. `psql -h localhost -U successbrian -l` — list DBs
2. `psql -h localhost -U successbrian -d <db> -c "\dt"` — list tables
3. `psql -h localhost -U successbrian -d <db> -c "\d <table>"` — verify columns
4. Never assume table location based on memory or prior sessions