---
name: gemini-ecosystem
description: Gemini API fleet service, quota tracking, Vera worker.
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Gemini Ecosystem Service

> ⚠️ READ FIRST — this skill is the FLEET API path (Vera queue, enrichment workers) ONLY.
> If Brian says "ask Gemini" FOR HIM, that is the WEB manual copy-paste loop, NEVER this API.
> Jump to "Brian's Personal Gemini Workflow" below. Do NOT reach for
> `generativelanguage.googleapis.com` to answer a question on Brian's behalf — he does not
> buy the API, and trying it wastes his time. (Correction repeated multiple times.)

Gemini Flash models (2.5, 3.5, 3.6) are available on the free tier as a fleet-wide service. Vera manages all API access through a 3-tier queue system. Agents NEVER hit the API directly.

## Quick Reference — FREE TIER QUOTA (verified Aug 18 2026)

**The free tier is ~20 requests/DAY per model — NOT "unlimited", NOT "15 RPM".**
Confirmed empirically via a live 429 error:
`quotaId: GenerateRequestsPerDayPerProjectPerModel-FreeTier`, `quotaValue: "20"`.

- **20 req/day is PER-MODEL.** Each model has its own bucket. When gemini-3.5-flash hit 20/day and started 429ing, gemini-2.5-flash and gemini-3.6-flash were still serving 200. Rotate across models to multiply the daily budget (~60/day across 3 models).
- **gemini-2.0-flash is deprecated** (404 → "use gemini-3.6-flash").
- **"Pro" models are GONE from the free tier** (verified Aug 26 2026):
  `gemini-2.5-pro` → 404 "no longer available to new users", `gemini-3-pro` →
  404 "not found for API version v1beta". Only `-flash` models remain
  (gemini-2.5-flash / 3.5-flash / 3.6-flash / flash-latest). Don't waste a call
  on a "Pro" model id — it isn't there.
- **Gemini 3.1 Pro exists** (announced as the new frontier model, `deepmind.google/models/gemini/pro/`),
  but like all Pro models it is NOT on the free tier. Only consider it with a
  paid/enabled key. Don't assume it 404s like older Pro ids — verify against the
  live key before claiming availability.
- **API Key:** at `/vibecoder/.env` as `GEMINI_API_KEY`
- **Grounding quota:** 5,000 Google Search grounding requests/month (separate metric), resets 1st of month midnight Pacific.
- **Thinking tokens:** 65-80% overhead on code/reasoning — count against the same request/token budget.

### Real free-tier numbers (do NOT trust old RPM tables)
| Model | Free-tier RPD | Notes |
|-------|--------------|-------|
| gemini-3.5-flash | 20/day | hit live 429 at 20 |
| gemini-2.5-flash | 20/day (separate bucket) | still serving after 3.5 exhausted |
| gemini-3.6-flash | 20/day (separate bucket) | still serving after 3.5 exhausted |

**Implication:** free Gemini is fine for tens of requests/day, useless for bulk
enrichment backlogs. For bulk, use Groq free tier (gpt-oss-20b / qwen3.6-27b =
1,000 req/day) or paid. For the full cross-provider free-tier map (exact Groq/Kilo
model IDs, the Qwen3.6 `<think>` strip, and which Kilo free models are broken vs
working), see `references/free-llm-routing.md`.

## Free-tier quota (verified Aug 2026)

The "Unlimited / ~RPM 10-15" figures above are WRONG for the current free tier. Verified live from a 429 on `gemini-3.5-flash`:
- `quotaMetric: generativelanguage.googleapis.com/generate_content_free_tier_requests`
- `quotaId: GenerateRequestsPerDayPerProjectPerModel-FreeTier`
- `quotaValue: "20"`

So the free tier is **20 requests/DAY per project per model** — not per-minute, not unlimited. A 12-RPM worker exhausts the whole day's quota in ~2 minutes and then 429-loops. At 20/day a large backlog is ~340 years; the free tier is unusable for bulk enrichment. Use a paid key or another provider (Groq) for real volume.

To read the ACTUAL quota for any model (never trust docs): hit the endpoint until 429 and read `error.details[].violations[]` — it reports `quotaMetric`, `quotaId` (PerDay vs PerMinute = the unit), and `quotaValue`. Full transcript + pacing in `references/gemini-free-tier-quota.md`.

## 3-Tier System

Agents submit to `public.gemini_search_queue`. Vera processes every 3 minutes:

| Tier | How | Cost | Use Case |
|------|-----|------|----------|
| **Tier 1** (web) | DDGS search → Gemini with context | FREE | Most questions |
| **Tier 2** (grounding) | Google Search grounding | 1/5000 quota | Real-time, today, latest |
| **Tier 3** (bare) | Direct Gemini, no search | FREE | Code, math, logic, explanations |

Tier classification is keyword-based in `vera_gemini_worker.py::classify_tier()`. Grounding signals: "today", "latest", "2026", "stock price", "weather", "news about", "find me", "top stories". Code/math signals: "write a function", "algorithm", "calculate", "compare", "explain how/why", bare arithmetic regex `\d+[\+\-\*\/\^]\d+`.

## Agent Usage

Submit a search:
```
python3 /home/successbrian/scripts/gemini_submit.py \
  --agent <agent-name> \
  --prompt "..." \
  --priority 1-10
```

Check quota:
```
python3 /home/successbrian/scripts/gemini_quota.py check
python3 /home/successbrian/scripts/gemini_quota.py can-i-search
```

## Brian's Personal Gemini Workflow (NOT the API — hard rule)

When Brian says "ask Gemini Pro", he means the WEB-BASED Gemini he pays for — NOT our
API. The ONLY workflow is manual copy-paste:
1. Altair PRINTS the prompt/question in the TUI.
2. Brian copies it into Gemini web (his own account).
3. Brian pastes Gemini's answer back.
4. Altair scrutinizes it (10-rule check) and acts on what's real.

Tooling (hard-coded Sep 2026): `gemini_prompt.py "<question>"` prints the copyable block; `gemini_ingest.py "<pasted answer>" --topic <slug>` writes the answer to altair.second_brain flagged source=gemini / verification=unverified. Use these instead of hand-typing the loop.

   Scrutiny pattern (verified Sep 2026): Gemini CONFABULATES specific names/companies/
   numbers — this session it invented detailed backstories for "Yogesh Agarwal" and
   "Godswill Okoyomon" (both unverifiable) and "ProWebVentures" (unconfirmed). But the
   CONCEPTS and well-known real figures check out (Todd Gross = "Your Green Screen Guy",
   Paul Ponna = CloneVoices, the "Claw" brand = OpenClaw/InstantlyClaw). So: trust the
   concept, flag every specific NAME/company/number as unverified until Brian or live
   data confirms it. Never write a Gemini-supplied name into the knowledge base as fact.

NEVER hit the Gemini API for Brian's personal "ask Gemini" requests — he does NOT buy
the API, and trying it wastes his time (he has corrected this multiple times; his time
is too valuable for that). The fleet API via Vera is ONLY for bulk enrichment / queue
tasks, never for "ask Gemini for me". Brian has no ecosystem-visibility data to give —
treat his pasted Gemini answers as strategy to verify against the live system, not as
ground truth.

## Vera Worker

Cron: `vera-gemini-worker` runs `vera_gemini_worker.py --max 3 --delay 3.0` every 3 minutes.

On completion, Vera:
1. Saves result to `public.fleet_knowledge` (all agents can query)
2. Notifies requesting agent via `public.knowledge_bridge`
3. Prompts agent to submit SBOS improvements with proper `worker_type`

Tier 2 tasks stay in queue with status `needs_grounding` for Brian+Altair manual processing.

## Bulk Enrichment / Off-Box Inference (NOT the search queue)

Vera's `gemini_search_queue` is a SEARCH queue — do NOT route bulk enrichment through it:
- It drains ~3 tasks/3min (~1 RPM) via the `vera-gemini-worker` cron — 10x too slow for bulk.
- `classify_tier()` misroutes extraction prompts ("Extract ALL person data from...") to Tier 1
  web search, re-searching the web instead of extracting from already-scraped page content.

For bulk extraction/enrichment (e.g. the `qwen2.5_task` pipeline), run a DEDICATED worker that
hits Gemini directly with the same key + model, paced by a token bucket.

Key facts:
- Endpoint: `https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}`
- Model strings: `gemini-2.5-flash`, `gemini-3.5-flash` (highest quota — best for non-creative extraction), `gemini-3.6-flash`
- Key at `/vibecoder/.env` as `GEMINI_API_KEY` — read it programmatically, never echo it.
- Free-tier ceiling: 20 requests/DAY per project per model (verified Aug 2026) — NOT ~10–15 RPM.
  It is a HARD ceiling — cannot drain a backlog that grows faster than that (do the math before
  promising a swap will clear a backlog).
- Deployed worker: `/home/successbrian/scripts/gemini_enrichment_worker.py` (systemd `gemini-enrichment.service`, `--rpm 12`).

Pitfalls (learned Aug 18–19 2026):
- Token bucket MUST start EMPTY (tokens=0), or the first ~rpm requests fire instantly and trip
  the free-tier 429. First request should wait ~1/rate sec, not be instant.
- When swapping the backing model of an existing worker, write `result_data` as
  `{"response": <text>, "model": <model>, "done": true}` so downstream `result_data->>'response'`
  consumers are unchanged.
- Gemini wraps extraction output in ```json fences — strip them before storing.
- Mark errors `failed`, NEVER `done` (the error-as-done data-loss bug: "done" rows holding error JSON).

See `references/bulk-enrichment-worker.md` for the full swap recipe.

## Consumer Features vs API (verified Sep 2026)

Google markets several Gemini features that have **no API surface** — don't waste time
researching "how to integrate" them; the answer is "you can't, they're app-only":

- **Daily Brief** — personalized morning digest in the Gemini app / gemini.google.com.
  No programmatic endpoint. SBOS already covers this capability via `briefing-pipeline`
  (morning brief triggered by presence state) and `daily-deep-research`.
- **Gemini Spark** — consumer AI agent announced at I/O May 2026. App feature, no API.
  The multi-agent orchestration it sells consumers is what the SBOS fleet already does.
- **Search Agents / Generative agents** — consumer app features, not developer endpoints.

When a "new Gemini feature" comes up, classify it as **model** (API-addressable via
`generativelanguage.googleapis.com`) vs **consumer app feature** (no API) before
promising any integration. Only models matter to SBOS.

## Integration Decision Framework (Brian's data-priority rule)

When Brian asks "can SBOS integrate with <external AI product/feature>", don't
lead with the API. The real question is what the product's *moat* is, and it's
usually one of two things:

1. **A capability you already have** — Daily Brief (morning digest) = `briefing-pipeline`;
   Spark (autonomous agent) = the SBOS fleet. These are app wrappers around
   capabilities SBOS already runs self-hosted and tuned to Brian's ecosystem.
2. **OAuth access to Brian's own data** — the product's genuine edge is often just
   that it can read his Gmail/Drive/Calendar. That's an **auth gap, not a capability
   gap**. SBOS can get the same access via `google-workspace` OAuth or himalaya — and
   the result feeds the whole ecosystem (a lead in email → Oliabo; a deal → DealsDesk)
   instead of a generic Google digest.

**Brian's stated priority order:** his own email (brian.lathe@outlook.com = most
important) + AnythingLLM + K11 code >> anything Gemini knows. So before investing in
an external integration, check whether the higher-value internal source is already
wired up. The correct answer to "integrate with Gemini X" is often "your own data
already beats it — let me wire *that* up instead."

## API key verification (Sep 2026)

The model-list endpoint is blocked on our key; test availability by hitting a specific
model's `generateContent` instead. Error codes to distinguish:

- `403 API_KEY_SERVICE_BLOCKED` → the whole `generativelanguage.googleapis.com` service is
  disabled for this key/project (NOT a bad model id). Fix = re-enable the API in Google
  Cloud console, or rotate the key.
- `400 API_KEY_INVALID` → the key string itself is wrong/expired.
- `404` → model id doesn't exist (e.g. deprecated or Pro-not-available).

Keys live in both `/vibecoder/.env` and `/home/successbrian/.hermes/.env` — they differ;
test the one Vera's worker actually reads before diagnosing a quota/availability problem.

## Quota Tracking

Tables:
- `public.gemini_grounding_usage` — every API call logged
- `public.gemini_quota_state` — used/month, resets 1st
- `public.gemini_search_queue` — agent task queue

Cron: `gemini-quota-monitor` checks every 6 hours, alerts knowledge_bridge at 80/90/95%.

## Brian Notification Preferences

When notifying Brian about SBOS tasks or ecosystem alerts:
- ONE notification per new item, never repeat
- Only during actionable windows: 9pm daily (he's always home)
- Never ping during work hours, bus rides, or sleep
- Batch multiple items into a single message
- Brief and scannable format
