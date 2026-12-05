# Database Target — legacy-guestbook-api

**IMPORTANT: All new scrapes go to `people_unified`, not `ecosystem_central`.**

The old `ecosystem_central` database is being deleted. All agents must write to the unified database.

## Write targets:

| Data | Table | Columns |
|------|-------|---------|
| Tribute writer (living lead) | `people_unified.people` | first_name, last_name, source='legacy_guestbook_{city}', city, state |
| Email (if found) | `people_unified.emails` | person_id, email, source='legacy_guestbook' |
| Enrichment trigger | `people_unified.tasks` | person_id, task_type='msv_enrich', status='pending' |

## DO NOT use:
- `ecosystem_central.oliabo_leads` — deprecated
- Redis or queues

## Connection:
```
psql -U successbrian -d people_unified
Schema: people
```
