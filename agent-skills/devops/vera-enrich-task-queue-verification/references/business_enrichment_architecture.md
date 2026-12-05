# Business Enrichment Architecture — Session Notes (Sep 8 2026)

## Current State

### Vera (People Enrichment)
- **Service**: `vera_enricher.service` (systemd)
- **Table**: `people.tasks` (task_type = `vera_enrich`)
- **Method**: SearXNG search → page fetch → email/phone extraction → junk filters → name-matching gate → Groq Qwen 3.6 LLM extraction
- **Terminal state**: `people.people.vera_result` = `found` / `no_contacts_found` / `invalid_name`
- **Status**: Idle (0 pending tasks, exited gracefully after 5 empty cycles)

### Organization Enrichment (Businesses)
- **Workers**: 3× `wildcard-worker@5,6,7` (systemd, running 2+ days)
- **Table**: `people.org_tasks` (task_type = `org_enrich`)
- **Method**: BBB.org scrape (curl + preloaded JSON parsing) → Playwright Firefox Google fallback
- **Seeding**: From `people.organizations` where `status='lead'`, missing phone/email, has city+state
- **Rate**: 25 seeds/cycle, 1 claim/cycle/worker (slow & steady)
- **Status**: Active, processing ~100s of tasks/hour

### Key Tables
| Table | Purpose |
|-------|---------|
| `people.organizations` | 46,247 orgs (39,106 missing phone) |
| `people.org_tasks` | 451 pending (186 `enrich`, 67 `org_website/contact/social`, 50 `institution_enrich`) |
| `people.org_emails` | Email storage for orgs |
| `people.business_affiliations` | Person↔Org links (from OpenCorporates) |

### Stuck Tasks
- 5,782 `org_enrich` tasks in `in_progress` from July/August (stale claims)
- Notes show repeated `[claimed by wildcard-X]` / `[released_stale]` cycles
- Root cause: workers claiming but not completing (BBB rate limits? Playwright timeouts?)

## To Add Vera-Style LLM Enrichment for Businesses

### Option 1: Add Handler to Wildcard Worker (Recommended)
Add `vera_org_enrich` handler to `wildcard_worker.py`:
- Use Vera's SearXNG + Groq Qwen extraction approach
- Search context: org name, city, state, website, industry, tags
- Extract: phone, email, website, social, description, employee count, revenue signals
- Write to `people.organizations` (primary_phone, primary_email, website, extra_data) + `people.org_emails`
- Target same `org_enrich` task type — existing 3 workers pick it up

### Option 2: New Standalone Service
Create `vera_org_enricher.py` service (like people Vera):
- Runs as systemd daemon
- Claims from `people.org_tasks` with `task_type = 'vera_org_enrich'`
- Full Vera pipeline adapted for org data

## Key Files
- `/home/people_enricher/scrapers/msv/wildcard_worker.py` — Main handler registry
- `/home/people_enricher/scrapers/vera/vera_enricher.py` — People Vera (reference implementation)
- `/home/people_enricher/scrapers/msv/org_enricher.py` — Standalone BBB enricher (alternative approach)
- `/etc/systemd/system/wildcard-worker@.service` — Worker service template

## Verification Queries
```sql
-- Org enrichment queue status
SELECT task_type, status, COUNT(*) 
FROM people.org_tasks 
GROUP BY task_type, status 
ORDER BY task_type, status;

-- Orgs missing phone
SELECT COUNT(*) FROM people.organizations 
WHERE primary_phone IS NULL OR primary_phone = '';

-- Stuck in_progress tasks
SELECT * FROM people.org_tasks 
WHERE task_type = 'org_enrich' AND status = 'in_progress' 
ORDER BY created_at LIMIT 10;
```

## Next Steps
1. Decide on integration approach (Option 1 vs 2)
2. Implement handler/service
3. Test with a few orgs
4. Deploy and monitor