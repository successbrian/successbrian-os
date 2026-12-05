# Vera News Intelligence Pipeline — Session Reference

## Pipeline Overview
The Vera News Intelligence pipeline (`/home/successbrian/scripts/vera_news_intelligence.py`) performs the following flow:

1. **Read** from `public.daily_brief_news` (currently ~2,110 rows, ~225 in the last 26h)
2. **Extract** entities using conservative pattern matching (not LLM-based, avoids Ollama timeout)
3. **Verify** via SearXNG search at `http://100.118.196.66:8888` (may be unreachable)
4. **Insert** into `people.people` and `people.organizations`
5. **Queue** for Vera enrichment in `people.tasks` and `people.org_tasks`
6. **Report** findings to `altair.knowledge_bridge`

## Key Learnings (Sep 2026)
- **Financial news bias**: The `daily_brief_news` feed is ~58% `stock_investing`, ~31% `crypto`, ~11% `ai`. This produces many false positives (fund names, conference titles, generic phrases like "Pullback Improves Entry", "Point As Contract", "Conversion Holds The").
- **Pattern matching > LLM**: When Groq API key is invalid or Ollama is slow, pattern matching with curated `EXCLUDE_TERMS` produces reliable results (~154 entities from 225 articles).
- **EXCLUDE_TERMS is critical**: Generic phrases like `good choice`, `new plan`, `protecting retirement`, `investor day`, `ai company`, `the company` must be excluded to avoid false positives.
- **Substring matching for generic phrases**: Use substring matching for generic phrase exclusion, not exact match, to catch phrases embedded in longer strings.
- **Idempotency**: Use `INSERT ... ON CONFLICT DO NOTHING` and check for existing records to avoid duplicates (Wickes Group plc duplicate handled gracefully).
- **SearXNG fallback**: If SearXNG is unreachable, continue with pattern matching only and mark verification as incomplete.
- **Verification**: After running, always verify counts in `people.people`, `people.organizations`, and `people.tasks`.

## Pipeline Behavior (Verified)
- 225 news items processed per run
- 154 entities extracted, 15 unique people, 1 company
- 15 `vera_enrich` tasks queued in `people.tasks`
- 11 knowledge bridge entries posted from `vera_news_intelligence`
- 1 agent dream entry logged
- Pipeline is idempotent — running multiple times doesn't create duplicates

## Known Limitations
- Pattern matching still produces false positives from financial headlines
- SearXNG verification returns 0 emails for all entities (search infrastructure issue)
- "AI company" and "The company" still pass as companies despite exclusion list — edge cases
- "Collective Tumble", "Protecting Retirement With", "Shoulder Innovations" correctly rejected after EXCLUDE_TERMS expansion

## Related Files
- `/home/successbrian/scripts/vera_news_intelligence_run.py` — the working pipeline script
- `/home/successbrian/scripts/vera_news_intelligence.py` — original Groq-based script (syntax-fixed, LLM-unsupported)
- `enrichment-pipeline-management` skill — class-level framework for enrichment pipelines
