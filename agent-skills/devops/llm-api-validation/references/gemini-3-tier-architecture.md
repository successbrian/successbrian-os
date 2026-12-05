# Gemini Ecosystem 3-Tier Architecture

**Designed:** August 10, 2026 — Altair + Brian session.

## Architecture

Agents submit to `gemini_search_queue`. Vera processes every 3 minutes. She routes each request through one of 3 tiers:

```
Agent → gemini_search_queue → Vera (every 3m) → 3-tier routing:
                                                  │
  ┌───────────────────────────────────────────────┤
  │                                               │
  ▼                                               ▼
Tier 3: BARE                              Tier 1: DDGS
Code/math/logic                           Web search → context
→ Gemini directly                         → Gemini answers
  (free, no quota)                          (free, unlimited)
                                              │
                                              │ (if DDGS insufficient)
                                              ▼
                                         Tier 2: GROUNDING
                                         Google-quality search
                                         → Queued for Brian/Altair
                                           (5,000/month)
```

## Tier Classification

Agents dump ALL requests in the queue. Vera classifies by prompt type, not by agent request:

| Tier | Criteria | Example prompts | Cost |
|------|----------|----------------|------|
| **Tier 3: BARE** | Code, math, logic, timeless knowledge | "Write a Python sort function", "Explain Manacher's algorithm" | Free, unlimited |
| **Tier 1: DDGS** | Current info, web-searchable facts | "Weather Minneapolis today", "Top Python ML libraries 2026" | Free, unlimited |
| **Tier 2: GROUNDING** | Real-time, specific, needs Google quality | "Latest HN stories right now", "Current NVIDIA stock price" | 5,000/month, manual |

## Vera Worker: `vera_gemini_worker.py`

Location: `/home/successbrian/scripts/vera_gemini_worker.py`

- Runs every 3 minutes via cron (`vera-gemini-worker`)
- Pulls pending from `gemini_search_queue` ordered by priority
- Routes based on prompt classification (TBD: implement classifier)
- Respects Gemini per-model rate limits (stops on 429)
- Posts results back to queue + knowledge_bridge
- Currently: Tier 2 only (grounding). DDGS and bare tiers need implementation.

## Agent Submission: `gemini_submit.py`

Location: `/home/successbrian/scripts/gemini_submit.py`

```bash
python3 ~/scripts/gemini_submit.py \
  --agent blog-specialist \
  --prompt "Find top SEO trends August 2026" \
  --model gemini-2.5-flash \
  --priority 3
```

Agents don't hit the Gemini API directly. They only write to the table.

## Database Tables

- `public.gemini_search_queue` — request queue (pending → processing → done/failed)
- `public.gemini_quota_state` — monthly grounding counter (auto-reset 1st of month)
- `public.gemini_grounding_usage` — per-request audit log

## Cron Jobs

| Job | Schedule | Purpose |
|-----|----------|---------|
| `vera-gemini-worker` | */3 min | Process search queue |
| `gemini-quota-monitor` | */6 hours | Alert at 80/90/95% usage |

## DDGS Discovery

See `references/ddgs-free-search.md`. Key finding: `ddgs` Python package provides free web search with no key, no quota. This makes Tier 1 effectively unlimited.

## Quota Tracking

```bash
python3 ~/scripts/gemini_quota.py check        # Full status
python3 ~/scripts/gemini_quota.py can-i-search # Quick yes/no
```

Monthly grounding quota: 5,000 searches. Resets 1st of month at midnight Pacific (2am CDT).
