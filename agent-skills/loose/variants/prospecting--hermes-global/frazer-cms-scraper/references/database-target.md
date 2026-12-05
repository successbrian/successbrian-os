# Database Target — frazer-cms-scraper

**IMPORTANT: All new scrapes go to `people_unified`, not `ecosystem_central`.**

The old `ecosystem_central.oliabo_leads` table is being deleted. All agents must write to the unified database.

## Write targets:

| Data | Table | Columns |
|------|-------|---------|
| Person (deceased) | `people_unified.people` | first_name, last_name, source='frazer_cms_funeral_{city}', city, state, deceased=true |
| Survivors | `people_unified.personal_connections` | person_id (deceased), connected_name (survivor), source='frazer_cms_obituary' |
| Enrichment trigger | `people_unified.tasks` | person_id, task_type='msv_enrich', status='pending' |

## DO NOT use:
- `ecosystem_central.oliabo_leads` — deprecated, being deleted
- `ecosystem_central.lead_scraper.*` — deprecated
- Redis or external queues

## Connection:
```
psql -U successbrian -d people_unified
Schema: people
```
