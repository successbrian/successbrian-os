# Gemini Grounding Infrastructure — Vera 3-Tier Worker

Built Aug 10, 2026 by Altair. Updated with quality benchmarks, DDGS integration, and learning loop.

## Architecture

```
Agent → gemini_submit.py → gemini_search_queue (PG) 
                              ↓
                    Vera cron (every 3 min)
                              ↓
                    classify_tier(prompt)
                    ┌─────────┼─────────┐
                    ↓         ↓         ↓
                Tier 3     Tier 1     Tier 2
                (bare)     (web)    (grounding)
                    ↓         ↓         ↓
              Gemini     DDGS→Gemini  Queue for
              direct     (free)      Brian+Altair
                    ↓         ↓
              fleet_knowledge   knowledge_bridge
              (all agents       (notify + prompt
               learn)           to find improvements)
```

## Scripts

| Script | Path | Purpose |
|--------|------|---------|
| Vera Worker | `~/scripts/vera_gemini_worker.py` | Processes queue, 3-tier routing, learning loop |
| Agent Submit | `~/scripts/gemini_submit.py` | Agents submit: `--agent <name> --prompt "..." --priority 3` |
| Quota Tracker | `~/scripts/gemini_quota.py` | `check`, `can-i-search`, `log`, `reset-check` |
| Telegram Send | `~/scripts/send_tg.py` | Outbound delivery via Bot API (coexists with OpenClaw) |

## Database Tables (public schema)

| Table | Purpose |
|-------|---------|
| `gemini_search_queue` | Agent requests. Statuses: pending→processing→done/failed/needs_grounding |
| `gemini_quota_state` | Monthly tracking. 5000 limit, resets 1st of month midnight Pacific (2am CDT) |
| `gemini_grounding_usage` | Audit log per API call |
| `fleet_knowledge` | QA pairs saved for all agents to learn from |

## API Key

- Location: `/vibecoder/.env` (Brian's canonical credential store)
- Models: gemini-2.5-flash, gemini-3.5-flash, gemini-3.6-flash
- Free tier: unlimited text, 5000/mo grounding searches

## Rate Limits & Quality (tested Aug 10, 2026)

| Model | Burst | Sustained RPM | Quality | Notes |
|-------|-------|---------------|---------|-------|
| gemini-2.5-flash | 6 | ~10 | Good | Grounding WORKS on free tier |
| gemini-3.5-flash | 15 | ~10-15 | Mixed | Best quota but safety filter blocks creative content |
| gemini-3.6-flash | 7 | ~7-10 | Best | Most efficient, best all-rounder |

- Limits are PER-MODEL (independent pools) — ~25 RPM combined rotating all 3
- Thinking tokens = 65-80% overhead on code/reasoning tasks
- 2.5 Flash: 4,530 thought tokens on code (2-3x more than others). Verbose but thorough.
- 3.6 Flash is primary recommendation. 3.5 Flash for non-creative only.

## 3-Tier Classification Logic

**Tier 2 (GROUNDING — stays queued):**
Keywords: "today", "right now", "latest", "current", "2026", "stock price", "weather", 
"breaking", "live", "find me", "search for", "top stories", "what happened"

**Tier 3 (BARE — no search):**
Code: "write a function", "debug", "algorithm", "implement", "refactor", "regex"
Math: "calculate", "solve", "equation", plus bare arithmetic (regex: `\d+\s*[\+\-\*\/\^]\s*\d+`)
Logic: "explain why", "explain how", "compare", "pros and cons", "how does"

**Tier 1 (WEB — DDGS, default):** Everything else.

## DDGS Web Search

- Package: `ddgs` (NOT `duckduckgo_search` — that was renamed)
- Install: `pip install ddgs`
- Free, no API key, no quota, no rate limit
- Returns title + body (300 chars) + URL per result
- Feeds top 3 results as context to Gemini (not used as standalone answer)

## Learning Loop

When Vera completes a Tier 1 or Tier 3 task:
1. Result saved to `fleet_knowledge` table (all agents can query)
2. Two knowledge_bridge messages sent to requesting agent:
   - DONE notification with result preview
   - Improvement prompt: "Review this. If it reveals opportunities, submit to SBOS via action_items with worker_type"
3. SBOS routing: `worker_type` field specifies which agent should handle (not 'brian' unless truly needed)

## Cron Jobs

| Job | Schedule | Purpose |
|-----|----------|---------|
| vera-gemini-worker | */3 min | Process queue, 3-tier routing, learning loop |
| gemini-quota-monitor | */6 hours | Alert fleet at 80/90/95% thresholds |

## Pitfalls

- **3.5 Flash safety filter**: Blocks creative content. Use 2.5 or 3.6 for creative tasks.
- **Grounding only on 2.5 Flash free tier**: 3.5 and 3.6 grounding unverified (exhausted during testing).
- **DDGS empty fallback**: When DDGS returns no results, falls back to bare Gemini.
- **Quota exhaustion**: 429 on 3.5/3.6 = RPM limit, not monthly. Wait 60 seconds.
- **fleet_knowledge saving**: Requires explicit conn.commit() after save_to_fleet_knowledge() — the function itself does NOT commit.
- **knowledge_bridge permissions**: Owner is `altair` user. successbrian needs INSERT + SELECT grants.
- **Monthly reset**: Midnight Pacific = 2am CDT. Not midnight local.
