# SearXNG Research Engine Architecture

## Problem
10/13 public SearXNG instances DOWN (SSL, DNS, 404). No research automation since July 31.

## Solution Deployed
- Self-hosted Node Echo instance as PRIMARY (weight 10, tried first)
- 4 healthy public fallbacks (weight 3 each)
- 8 unhealthy auto-skipped (weight 0)
- Auto-recovery: 3 consecutive failures → unhealthy, 3 successes → healthy
- Health check every 15 minutes via systemd timer

## 5 Core Functions in `ecosystem_central`

| Function | Purpose |
|----------|---------|
| `smart_search(query, type, max_results, blocklist)` | Weighted failover across instances, returns first success, Gemini Pro fallback if all fail |
| `execute_deep_research(query, ecosystem, session_type, content_types, keywords, competitors)` | Creates research_session, deep_research_ideas, logs everything, notifies knowledge_bridge |
| `research_content_pipeline(blog_id, keyword, competitor, content_type)` | Keyword gap analysis + competitor content + content opportunities + SEO performance |
| `cron_deep_research_daily()` | Every 6 hours: deep research for goals + Gemini 4x/day cycle + keyword research for 12 blog niches |
| `handle_research_request(request JSONB)` | Entry point when Brian says "search for X" — validates, routes to deep research + smart search |

## Integration Chain
```
Brian: "search for MLM compensation trends"
  → smart_search() → Node Echo (weight 10) → fail? → next instance (weight 3) → all fail? → Gemini Pro
  → Log in search_execution_log (with timing, errors, dids_score)
  → execute_deep_research() auto-creates research session
  → Knowledge bridge notified of all events
```

## Goals in SBOS (Initiative 15)
- Self-hosted SearXNG on Node Echo (critical)
- Deep research trigger system (critical)
- Content research pipeline (critical)
- Smart search failover (high)
- Research auto-cycle daily (high)
- Health monitoring (medium)

## Systemd Timers
- `research-deep-cycle.timer` — every 6 hours → `cron_deep_research_daily()`
- `search-health-check.timer` — every 15 minutes → ping all instances