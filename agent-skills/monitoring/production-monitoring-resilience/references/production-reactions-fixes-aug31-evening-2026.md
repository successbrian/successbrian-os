# production_reactions.py Fixes — Aug 31 2026 (Evening Cron)

## Summary
Three new findings from the Aug 31 2026 evening cron run of `production_reactions.py`.

---

## 1. `lead_scraper.oliabo_leads` Column Name: `discovered_at`, NOT `created_at`

**Symptom:** `production_reactions.py` crashed with:
```
ERROR: column "created_at" does not exist
LINE 1: SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > ...
```

**Root cause:** `lead_scraper.oliabo_leads` uses `discovered_at` (timestamp with time zone) as its timestamp column. It has no `created_at` column at all. The hardcoded query in `check_oliabo_scrapers()` used `created_at` — a column from a different table (`people.people` uses `created_date`, `lead_scraper.oliabo_edina_leads` uses `created_date`).

**Fix:**
```python
# In check_oliabo_scrapers(), change:
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour'
# To:
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE discovered_at > NOW() - INTERVAL '1 hour'
```

**Verification:**
```sql
-- Confirm discovered_at exists and created_at does not
SELECT column_name FROM information_schema.columns
WHERE table_schema='lead_scraper' AND table_name='oliabo_leads' AND column_name IN ('discovered_at','created_at');

-- Patched query should return rows (or 0) without error
SELECT count(*) FROM lead_scraper.oliabo_leads WHERE discovered_at > NOW() - INTERVAL '1 hour';
```

**Lesson:** Never assume column names are standard across tables. Each table in this fleet uses different timestamp column names:
- `lead_scraper.oliabo_leads` → `discovered_at`
- `lead_scraper.oliabo_edina_leads` → `created_date`
- `people.people` → `created_date`
- `people.tasks` → `created_at`
- `dealsdesk.deal_pipeline` → `created_at` / `updated_at`

---

## 2. Restaurant-Name Blocked Tasks Poisoning Vera Queue

**Symptom:** `vera_enrich` tasks showed 0 throughput for hours. `SELECT status, count(*) FROM people.tasks WHERE task_type='vera_enrich'` showed:
```
blocked | 91607
```
with `notes='restaurant'` for 80,646 of those rows.

**Root cause:** MSV/lead pipelines fed business names (e.g., "The Cheesecake Factory", "Olive Garden") into Vera's people-lookup. Vera's scraper rejected them as invalid person names, marking tasks `blocked`. These tasks accumulated in the queue, crowding out real person enrichment.

**Fix:**
```sql
UPDATE people.tasks
SET status='cancelled',
    completed_at=now(),
    notes=COALESCE(notes,'') || ' [altair-cron: restaurant-name-blocked-clearance 2026-08-31]'
WHERE task_type='vera_enrich'
  AND status='blocked'
  AND notes='restaurant';
-- Result: 80646 rows cancelled
```

**Aftermath:** vera_enricher.service restarted (89th restart) and cycled normally, but found `no_pending_vera_tasks`. The upstream task generator (MSV scraper → task inserter) stopped creating new vera_enrich tasks. This is a separate issue (upstream starvation, not worker failure).

**Prevention:** Add a name-format guard before inserting `vera_enrich` tasks:
```python
# Reject obvious business names
import re
def is_person_name(name):
    # Reject names with common business markers
    business_markers = ['restaurant', 'cafe', 'bar', 'grill', 'bakery', 'llc', 'inc', 'corp']
    return not any(m in name.lower() for m in business_markers)
```

---

## 3. Vera Service Restart Loop vs. Upstream Starvation

**Symptom:** `systemctl status vera_enricher.service` shows:
```
Active: active (running) since Mon 2026-08-31 20:22:51 CDT; 34s ago
restart counter is at 89
```
`journalctl` shows repeating:
```
ℹ no_pending_vera_tasks (cycle #1 empty)
💤 Sleeping 60s before next cycle...
```

**Root cause:** The worker is healthy but starved. The task generator stopped producing new `vera_enrich` tasks (0 pending). systemd's `Restart=always` keeps cycling because the process exits after 5 empty cycles (`Queue exhausted after 5 cycles, exiting gracefully`), but it finds no work on restart.

**Detection:**
```sql
SELECT count(*) as vera_pending FROM people.tasks WHERE task_type='vera_enrich' AND status='pending';
-- If 0: worker is idle, not broken
```

**Fix decision:** Do NOT restart vera. Fix the upstream task generator (MSV scraper → task inserter pipeline). Escalate only if the task generator process itself is dead.

**Lesson:** `RestartSec` + `Restart=always` creates a misleading "restart counter" metric. A high restart count looks like instability but may just be a worker idling through empty queues. Always check queue depth before "fixing" a restarting service.

---

## Verification Applied This Session

Every fix was verified before marking complete:

1. **Column fix:** Ad-hoc Python script confirmed `discovered_at` exists, `created_at` does not, patched query executes cleanly, old query crashes with expected error.
2. **Task clearance:** `SELECT count(*)` confirmed 80,646 rows cancelled.
3. **MSV scrapers:** `ps aux` confirmed workers running; `SELECT count(*) FROM people.tasks WHERE task_type='msv_lookup' AND status IN ('completed','done') AND completed_at > now() - interval '1 hour'` confirmed 362+ completions/hr.

**verify-on-skill rule:** Any patch to a monitoring/reaction script must include a verification step (ad-hoc script or direct DB query) proving the fix works. Never mark a fix complete without verification.
