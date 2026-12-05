# Gemini Ecosystem Integration — Aug 10, 2026

## Available Models (Free Tier)

All 3 Flash models work on free tier with per-model rate limits:

| Model ID | Burst Limit | ~RPM | Notes |
|----------|------------|------|-------|
| `gemini-3.6-flash` | 7 | 7-10 | Best quality/efficiency ratio. PRIMARY. |
| `gemini-2.5-flash` | 6 | 10 | Google Search grounding works. FALLBACK. |
| `gemini-3.5-flash` | 15 | 10-15 | Trigger-happy safety filter (blocks creative). NON-CREATIVE ONLY. |

**Quality ranking:** 3.6 > 2.5 > 3.5
**Thinking tokens:** 65-80% overhead on code/reasoning tasks. Count toward TPM.
**Combined:** ~25 RPM rotating all 3 models.
**Limits are per-model** — using one doesn't consume another's quota.

## API Key

Location: `/vibecoder/.env` as `GEMINI_API_KEY`
Also stored at: `~/.gemini_api_key` (chmod 600)

## Google Search Grounding

- **Monthly quota:** 5,000 searches (shared across all models)
- **Reset:** 1st of each month at midnight Pacific (2am CDT)
- **After quota:** $14 per 1,000 searches on paid tier
- **Free tier cost:** $0 for text input/output, searches count against 5K limit
- **Only 2.5 Flash** confirmed working with grounding. 3.5/3.6 may also support it.

Grounding burns quota ONLY when the model actually executes a Google search.
Regular text generation doesn't count.

## 3-Tier Vera Worker System

Agents submit to `public.gemini_search_queue`. Vera processes every 3 minutes:

**Tier 1 (FREE):** DDGS web search → feed results as context to Gemini → answer
  - Uses `ddgs` Python package (no API key needed)
  - No grounding quota burned
  - Falls back to bare Gemini if DDGS returns empty

**Tier 2 (GROUNDED):** Needs Google Search quality
  - Marked `needs_grounding` in queue
  - Queued for Brian+Altair manual processing
  - Triggered by signals: "today," "latest," "2026," "stock price," "weather," "find me"

**Tier 3 (BARE):** Pure code/math/logic
  - Straight to Gemini, no search at all
  - Triggered by: code, math, logic/comparison signals, bare arithmetic patterns

### Classification Rules

Tier 2 signals: 'today', 'right now', 'latest', 'current', 'just happened',
               'this week', 'this month', '2026', 'breaking', 'live',
               'stock price', 'weather', 'news about', 'what happened'

Tier 3 signals: 'write a function', 'debug', 'code', 'python', 'javascript',
               'algorithm', 'implement', 'refactor', 'calculate', 'solve',
               'explain why', 'explain how', 'compare', 'how does'

Bare arithmetic regex: `\d+\s*[\+\-\*\/\^]\s*\d+` → auto Tier 3

Default: Tier 1 (try web search first)

## Quota Tracking

CLI tool: `~/scripts/gemini_quota.py`
  - `check` — full status with per-model breakdown
  - `can-i-search` — yes/no + remaining count
  - `log` — record a search with model/label/tokens
  - `reset-check` — auto-reset if new month detected

Tables:
  - `public.gemini_quota_state` — 5000 monthly limit, current usage, reset date
  - `public.gemini_grounding_usage` — per-call audit log
  - `public.gemini_search_queue` — Vera's work queue
  - `public.fleet_knowledge` — all answered questions for fleet learning

Cron: `gemini-quota-monitor` (every 6 hours, alerts at 80/90/95%)

## Agent Submission Pattern

```bash
python3 ~/scripts/gemini_submit.py \
  --agent blog-specialist \
  --prompt "Latest SEO trends August 2026" \
  --priority 3
```

Or directly:
```sql
INSERT INTO public.gemini_search_queue (requesting_agent, prompt, priority)
VALUES ('seo-specialist', '...', 5);
```

## Fleet Learning Loop

On each successful answer:
1. Result stored in `public.fleet_knowledge`
2. Agent notified via `public.knowledge_bridge`
3. Improvement prompt sent: "Review result → find opportunities → submit to SBOS with worker_type"

## Manual Gemini Pro Sessions

Brian still does deep research manually with Gemini Pro. Altair prompts: "Brian, we have X grounding requests queued." Brian types questions directly into Gemini, pastes responses back.

See `references/gemini-pro-question-framework.md` for question templates by domain.
