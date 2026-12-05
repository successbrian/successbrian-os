# Business Enrichment Gap Analysis (Sep 2026)

## Summary
MSV enriches people only. Organization enrichment is handled by separate pipelines with no Vera-style deep LLM extraction.

## Current Org Enrichment Pipelines

| Pipeline | Task Table | Task Type | Workers | Method | Output |
|----------|------------|-----------|---------|--------|--------|
| BBB/Google | `people.org_tasks` | `org_enrich` | 3× `wildcard-worker@5,6,7` | BBB.org scrape → Playwright Google fallback | `people.organizations` + `people.org_emails` |
| Qwen→SearXNG | `searxng_search_queue` | `organization` | `searxng_processor` | SearXNG search → LLM extraction | `people.organizations` |
| OpenCorporates | `people.tasks` | `opencorporates_lookup` | 1× `opencorporates-enricher@` | OpenCorporates API → officer data | `people.business_affiliations` + `people.organizations` |

## Vera (People) vs Business Gap

**Vera People Enrichment:**
- SearXNG search + page fetch
- Groq Qwen 3.6 LLM extraction (2-pass: name + intel)
- Junk email filtering + name-matching gate
- Terminal state tracking (`vera_result`)
- 578,509 completed

**Business Enrichment Missing:**
- No deep LLM extraction (only BBB phone/website + Qwen-seeded website/industry)
- No email extraction for orgs (1,155 Oliabo leads missing emails)
- No terminal state — stale tasks accumulate (5,782 `in_progress` from Jul/Aug)
- 39,106 / 46,247 orgs missing phone

## Recommended: Add `vera_org_enrich` Handler to `wildcard_worker.py`

**Why wildcard_worker:**
- 3 workers already running (`wildcard-worker@5,6,7`)
- Already claims `org_enrich` tasks from `people.org_tasks`
- Handler registry pattern makes it trivial to add
- Reuses existing BBB seeding logic

**Implementation:**
1. Add `@register_handler('vera_org_enrich')` function
2. Use Vera's SearXNG + Groq Qwen approach on org data:
   - Search context: org name, city, state, website, industry, tags
   - Extract: phone, email, website, social, description, employee count, revenue signals
3. Write to `people.organizations` (primary_phone, primary_email, website, extra_data) + `people.org_emails`
4. Could run as alternative to BBB handler or in sequence

**Alternative:** New `vera_org_enricher.py` service (standalone, like people Vera)

## Key Files
- `/home/people_enricher/scrapers/msv/wildcard_worker.py` — Handler registry
- `/home/people_enricher/scrapers/vera/vera_enricher.py` — People Vera reference
- `/home/people_enricher/scrapers/msv/org_enricher.py` — Standalone BBB enricher

## Verification Queries
```sql
-- Org enrichment status
SELECT task_type, status, COUNT(*) 
FROM people.org_tasks 
GROUP BY task_type, status;

-- Orgs missing phone
SELECT COUNT(*) FROM people.organizations 
WHERE primary_phone IS NULL OR primary_phone = '';

-- Stuck tasks
SELECT * FROM people.org_tasks 
WHERE task_type = 'org_enrich' AND status = 'in_progress' 
ORDER BY created_at LIMIT 10;
```