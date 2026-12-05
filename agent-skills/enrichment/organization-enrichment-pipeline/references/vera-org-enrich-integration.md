# Vera Org Enrichment Integration - Verified Working State

**Verified:** Sep 8 2026
**Session:** Altair main session with Brian
**Workers:** `wildcard-worker@5`, `wildcard-worker@6`, `wildcard-worker@7`

## Handler Details
**File:** `/home/people_enricher/scrapers/msv/wildcard_worker.py`
**Handler:** `@register_handler('vera_org_enrich')` → `handle_vera_org_enrich()`
**Helper Functions:** `groq_extract()`, `search_searxng()`, `fetch_page()`, `extract_contacts_org()`, `groq_enrich_org()`

## Configuration
| Setting | Value | Source |
|---------|-------|--------|
| GROQ_API_KEY | **Required** in `/vibecoder/.env` | Env var |
| GROQ_MODEL | `qwen/qwen3.6-27b` | Code |
| GROQ_RPM | 30 | Code |
| SEARXNG_URL | `http://100.118.196.66:8888` | Code / env |
| DAEMON_SLEEP | 15s | Code |
| MAX_CLAIM | 1 task/cycle | Code |

## Critical Fixes Applied (This Session)

### 1. Task Claiming Fix
**File:** `wildcard_worker.py` line ~470
**Before:** `claim_org_task()` only claimed `task_type = 'org_enrich'`
**After:** `claim_org_task()` claims `task_type IN ('org_enrich', 'vera_org_enrich')`
**Impact:** Vera org tasks now actually get processed by workers

### 2. Phone Extraction Fix
**File:** `wildcard_worker.py` line 314 in `extract_contacts_org()`
**Before:** `p = m.group(1)` — pattern has no capture groups
**After:** `p = m.group(0)` — returns full match
**Impact:** Prevents `IndexError: no such group` crashes

### 3. Independent Seeding
**File:** `wildcard_worker.py` `seed_org_tasks()` function
**Before:** Single check for ANY pending tasks blocked both types
**After:** Separate checks for `org_enrich` pending AND `vera_org_enrich` pending
**Impact:** Both task types seed independently when their respective queues are empty

## Pipeline Flow
```
people.organizations (status='lead', has city+state)
    → seed_org_tasks() → people.org_tasks (task_type='vera_org_enrich')
    → claim_org_task() (SKIP LOCKED on both types)
    → handle_vera_org_enrich():
        1. 4 SearXNG queries (contact, website, hiring, industry+location)
        2. Fetch top 2 pages per query (skip FB/LinkedIn)
        3. extract_contacts_org() → emails + phones from HTML
        4. groq_enrich_org() → structured JSON (phone, email, website, description, employee_count, hiring_signals, social, confidence)
        5. UPDATE people.organizations + INSERT people.org_emails
    → Task marked done with result_data
```

## Test Results (Sep 8 2026)

| Metric | Before Fix | After Fix |
|--------|------------|-----------|
| `vera_org_enrich` pending | 25 | 13 (processing) |
| `vera_org_enrich` done | 0 | 11 |
| Time to first completions | N/A | ~5 minutes |
| Workers processing | 0 | 3 (5,6,7) |
| Errors | `IndexError: no such group` | 0 (phone fix) |

## GROQ_API_KEY Blocker
**Without GROQ_API_KEY in `/vibecoder/.env`:**
- `groq_extract()` raises "GROQ_API_KEY not found"
- Falls back to basic regex extraction only (no structured JSON)
- Still finds phones/emails from SearXNG snippets + page fetches
- Missing: hiring_signals, description, employee_count, social_profiles, confidence scoring
- **Fix:** Add `GROQ_API_KEY=xxx` to `/vibecoder/.env`

## Verification Commands
```bash
# Check task queue
psql -h localhost -U postgres -d people_unified -c "
  SELECT task_type, status, COUNT(*) 
  FROM people.org_tasks 
  WHERE task_type IN ('org_enrich', 'vera_org_enrich') 
  GROUP BY task_type, status ORDER BY task_type, status;"

# Check enriched orgs
psql -h localhost -U postgres -d people_unified -c "
  SELECT o.id, o.name, o.primary_phone, o.primary_email, o.website, 
         o.extra_data->>'vera_enriched' as vera_enriched
  FROM people.organizations o
  JOIN people.org_tasks t ON t.org_id = o.id
  WHERE t.task_type = 'vera_org_enrich' AND t.status = 'done'
  ORDER BY t.id DESC LIMIT 10;"

# Check worker logs
journalctl -u wildcard-worker@5 -n 20 --no-pager
```