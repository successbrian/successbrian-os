# Vera Gemini Search Worker — 3-Tier System

**Added:** 2026-08-10 by Altair + Brian
**Location:** `/home/successbrian/scripts/vera_gemini_worker.py`
**Cron:** `vera-gemini-worker` runs every 3 minutes

## Vera's New Role

Vera is now a multi-functional ecosystem utility:
- **Enrichment** (original): holehe, MSV, people_unified
- **Gemini Search Gateway** (new): 3-tier routing for grounded web queries

## Architecture

```
Agent → gemini_search_queue → Vera (every 3m) →
  Tier 3 (BARE): Code/math/logic → Gemini directly (free)
  Tier 1 (DDGS):  DDGS web search → Gemini with context (free)
  Tier 2 (GROUNDING): Needs Google quality → queued for Brian+Altair (5K/month)
```

## Key Scripts

- `/home/successbrian/scripts/vera_gemini_worker.py` — Main worker (classifies + routes)
- `/home/successbrian/scripts/gemini_submit.py` — Agent submission helper
- `/home/successbrian/scripts/gemini_quota.py` — Monthly quota tracking (5K grounding)

## Learning Loop

On every successful answer, Vera:
1. Saves to `public.fleet_knowledge` table (all agents can query)
2. Posts to `public.knowledge_bridge` (notifies requesting agent)
3. Sends improvement prompt asking agent to review for SBOS opportunities

## Tables

- `public.gemini_search_queue` — Task queue (pending/processing/done/failed/needs_grounding)
- `public.fleet_knowledge` — Cross-agent knowledge repository
- `public.gemini_quota_state` — Monthly grounding counter
- `public.gemini_grounding_usage` — Per-request audit log

See `llm-api-validation` skill references for full Gemini API docs.
