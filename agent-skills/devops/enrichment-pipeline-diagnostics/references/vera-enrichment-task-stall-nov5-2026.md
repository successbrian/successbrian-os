# Vera Enrichment Task Stall — Nov 5 2026

## Finding
`people.tasks` table has **3,596 pending `vera_enrich` tasks** but NO worker is consuming them.

### Task Queue State
- `vera_enrich` pending: **3,596**
- `vera_enrich` completed: **603,214**
- `vera_enrich` cancelled: **95,722**
- `vera_enrich` not_found: **13,992**

Sample pending tasks:
| id | person_id | status | task_type |
|----|-----------|--------|-----------|
| 156489001 | 41967438 | pending | vera_enrich |
| 156489004 | 110741981 | pending | vera_enrich |
| 156489005 | 112525284 | pending | vera_enrich |

## Root Cause
`watch_enrich_feeder` cron runs every 30 min but **only processes `source LIKE 'egpu-%'` records**. It explicitly scopes to `egpu-*` source records and never touches the 211M `people.people` table. Therefore it never files or consumes `vera_enrich` tasks for general records.

No other worker polls `people.tasks` for `task_type='vera_enrich'` and `status='pending'`.

## Fix Required
A vera_enrich task consumer is needed — similar to how qwen_worker polls `people.tasks` for `task_type='qwen2.5_task'` and `status='pending'`. This would:
1. Query pending `vera_enrich` tasks from `people.tasks`
2. Dispatch them to the vera enrichment scraper
3. Update task status as completed/not_found/failed
4. Update `people.people` with enriched fields (`occupation`, `primary_email`, `whatsapp`, `city`, `state`)

## Extra Data Extraction Vector (Related)
23,881 records have `extra_data ? 'occupation'` but `occupation IS NULL`.
4,237 records have `extra_data ? 'emails'` but `primary_email IS NULL`.
4,239 records have `extra_data ? 'phones'` but `whatsapp IS NULL`.

A low-cost extraction cron could do:
```sql
UPDATE people.people SET occupation = extra_data->>'occupation' 
WHERE extra_data ? 'occupation' AND occupation IS NULL;
```
Analogous updates for email/phone from `extra_data->>'emails'` and `extra_data->>'phones'`.

## Sources
- Direct query: `SELECT COUNT(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending';`
- `watch_enrich_feeder.py` source code inspection — confirms egpu-* scope only
- `people.people` schema: 32 columns, `extra_data` jsonb type
