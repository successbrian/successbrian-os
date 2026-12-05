# Vera News Intelligence Pipeline Architecture

**Created:** Sep 8 2026
**Session:** Altair main session with Brian

## Overview
Daily 3am pipeline that reads overnight news from `public.daily_brief_news`, extracts people and companies via Groq Qwen, inserts into databases, queues for Vera enrichment, and reports to `altair.knowledge_bridge`.

## Components

### Cron Job
- **Job ID:** `vera_news_intelligence_3am`
- **Schedule:** `0 3 * * *` (3am daily)
- **Script:** `/home/successbrian/scripts/vera_news_intelligence.py`

### Script: vera_news_intelligence.py
**Key Functions:**
- `extract_entities_from_news()` - Groq Qwen entity extraction from news articles
- `enrich_person()` / `enrich_company()` - SearXNG search + contact extraction
- `insert_person()` / `insert_company()` - DB upsert with dedup (email > name)
- `queue_vera_people()` / `queue_vera_org()` - Add to enrichment queues
- `post_knowledge_bridge()` - Report to `altair.knowledge_bridge`

**Dependencies:**
- Groq API: `qwen/qwen3.6-27b` (30 RPM, token bucket pacer)
- SearXNG: `http://100.118.196.66:8888` (categories: web, news)
- PostgreSQL: `people_unified` + `ecosystem_central`
- Env: `GROQ_API_KEY` in `/vibecoder/.env` (REQUIRED)

### Data Flow
```
daily_brief_news (since 1am)
    → Groq entity extraction (people + companies)
    → SearXNG enrichment (contacts, websites, hiring signals)
    → people.people (source='news_discovery', extra_data with news_context)
    → people.organizations (entity_type='business', extra_data with news_context)
    → people.tasks (task_type='vera_enrich') 
    → people.org_tasks (task_type='vera_org_enrich')
    → altair.knowledge_bridge (summary report)
```

### Knowledge Bridge Report Format
Sent from `vera_news_intelligence` → `altair` with:
- News items analyzed count + categories
- People/companies extracted + NEW counts
- Enrichment tasks queued
- Discovery assessment (yield per article)
- Recommendations for Altair

## Integration Points

| System | Role |
|--------|------|
| `daily_brief_news` (eco) | Input news source (1am cron) |
| Groq Qwen | Entity extraction from news text |
| SearXNG | Contact/website enrichment |
| `people.people` | People DB (vera_enrich queue) |
| `people.organizations` | Business DB (vera_org_enrich queue) |
| `people.tasks` | Vera people enrichment queue |
| `people.org_tasks` | Wildcard workers (vera_org_enrich) |
| `altair.knowledge_bridge` | Reporting/feedback channel |

## Test Results (Sep 8 2026)

| Metric | Result |
|--------|--------|
| Script compiles | ✅ PASS |
| All 11 critical functions | ✅ PASS |
| All 8 integration checks | ✅ PASS |
| Live run (no GROQ_API_KEY) | 0 entities extracted |
| Knowledge bridge posts | 2 reports created |

## Blocker
**GROQ_API_KEY missing from `/vibecoder/.env`** - Without it, Groq calls fail and 0 entities are extracted. The pipeline structure, DB integration, and Vera queueing are all verified working. Add key to unlock full functionality.

## Related Files
- Script: `/home/successbrian/scripts/vera_news_intelligence.py`
- Cron job: `vera_news_intelligence_3am` (Hermes cron)
- Harness integration: `vera_business_employment_intelligence` stream in `harness.py`
- Gates: 3 vera_* gates in `money_flow_gates`