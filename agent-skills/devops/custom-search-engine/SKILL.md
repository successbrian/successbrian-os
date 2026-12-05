---
name: custom-search-engine
description: Use when building a custom SearXNG replacement pipeline.
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Custom Search Engine — Architecture & Build Plan

Replaces the fragmented SearXNG pipeline (15+ daemons, 2 SearXNG instances, bridge, watchdog) with a single Python binary + n8n orchestration.

## Core Architecture

```
Postgres Queue (ecosystem_central, FOR UPDATE SKIP LOCKED)
    → Stateless Searcher Workers
    → Engine Pool (token buckets, circuit breakers, IP rotation)
    → URL Dedup (pipeline.known_urls)
    → Web Fetch (httpx + trafilatura + Playwright fallback)
    → Content Dedup (simhash + blake2b)
    → AnythingLLM Check (embedding similarity)
    → Storage (people_unified + pipeline tables)
```

## Key Innovations

### Token Bucket Rate Limiting
Per-engine budgets prevent 429s: Google 100/day, Bing 1000/month, DuckDuckGo polite scrape, SearXNG local unlimited. Automatic fallthrough when engine exhausted. Queries go back to queue with retry delay — never crash, never get stuck.

### Circuit Breakers
5 consecutive errors = 5-min pause per engine. Auto-recovery on timer expiry. Prevents slamming dead endpoints.

### Federated Node Search
20 nodes × separate IPs = 20× rate limit capacity. Engine pool treats nodes as capacity multipliers. Node failure = automatic traffic shift.

### Pre-Search Gate
Before any HTTP request: check `pipeline.search_history` (did we search this?), AnythingLLM (do we already know this topic?), `people_unified` (do we already have this person?). Generates targeted queries for gaps only.

### URL Dedup
Single indexed lookup against `pipeline.known_urls`. After 6 months, 80%+ skip rate. Engine naturally runs cooler over time.

### Content Dedup
blake2b hash for exact matches, simhash for near-duplicates. Catches mirrors, syndication, spam.

### Morpheus Query Generation
Qwen 2.5 14B generates engine-optimized queries targeting specific profile gaps. Self-improving templates track which patterns produce the most new URLs.

### Predictive Pre-Fetching
New entity enters system → instantly queue all known source types (licenses, BBB, reviews, news, lawsuits, socials). By the time any agent asks, 90% is already fetched.

### Domain Authority Scoring
Every domain scored on information density after 100 fetches. Below 0.1 = auto-skip. Engine stops wasting bandwidth on garbage.

### Bandwidth-Aware Scheduling
Reads Brian's calendar from `life_calendar`. Deep night (2-6am): full throttle. Crew 2 hours: conservative. Sunday: maintenance mode.

### Dead URL Resurrection
404? Check archive.org, Google cache, filename search. Preserve content even when source restructures.

### Adversarial Verification
For every positive finding, search for the opposite (complaints, lawsuits, scams). Produces confidence scores, not just raw data.

---

## Three Lead Pipelines

### Pipeline 1: Company → Employee Discovery
Input: company name + city → domain resolution → hunter.io email pattern → LinkedIn/GitHub employee search → per-employee contact mapping.
Key: one verified email pattern unlocks entire company.

### Pipeline 2: Identity Resolution
Input: Person A + Person B attributes → pairwise comparison (name, phone, email, location, workplace, socials) → weighted scoring → same/different/needs_more_data.
Key: hard evidence (phone, email, LinkedIn) = instant resolution. Back-propagates attributes on merge.

### Pipeline 3: Automated Contact Mapping
Input: person + known attributes → holehe (100+ sites) → email finders → phone finders → social scraping → verification → WhatsApp detection → confidence scoring.
Key: cross-platform handle reuse = confidence boost.

---

## Database Tables (new)

```sql
pipeline.search_history (query_hash, searched_at, engines, new_urls_found, skipped_reason)
pipeline.known_urls (url_hash, url, domain, first_seen, last_fetched, fetch_status, content_hash)
pipeline.content_hashes (content_hash, simhash, source_url, anythingllm_doc_id)
pipeline.companies (id, name, domain, linkedin_url, employee_count_estimate, email_pattern)
pipeline.company_employees (company_id, person_id, role, confidence, source)
pipeline.identity_resolutions (person_a_id, person_b_id, match_score, tiebreaker, verdict, merged_into)
pipeline.handle_map (handle, platform, person_id, confidence, bio_match_score)
```

---

## n8n Integration

Engine runs as a standalone Python HTTP service (port 9100). n8n orchestrates workflows around it:

```
POST /search         → query → results
POST /company/employees → name → employee list
POST /identity/resolve  → {A,B} → verdict + score
POST /contacts/map      → person → full contact map
GET  /health            → pool status, rates, uptime
GET  /stats/domains     → domain authority scores
```

n8n owns: triggering, chaining, routing, retry logic, visibility (Brian sees everything at :5678).
Engine owns: performance, rate limiting, memory, complex logic, AnythingLLM bridge.

---

## Technology Stack

- Python 3.x + asyncio + httpx + trafilatura
- PostgreSQL (FOR UPDATE SKIP LOCKED for work queues)
- No Redis dependency
- Single binary, ~1,100 lines for core engine
- Full system: ~12-18 days to build

---

## Build Phases

| Phase | Deliverable | Days |
|-------|-------------|------|
| 1 | Engine pool + token buckets + 2 engines (SearXNG local + DuckDuckGo) | 1-2 |
| 2 | URL/content dedup + web_fetch | 1 |
| 3 | Pre-search gate + AnythingLLM bridge | 1-2 |
| 4 | PG schema + storage + stateless workers | 1 |
| 5 | Federated node search + IP rotation | 1-2 |
| 6 | ML query generation (Morpheus) | 1-2 |
| 7 | Domain authority + self-improving templates | 1-2 |
| 8 | Predictive pre-fetching + adversarial search | 1-2 |
| 9 | Bandwidth scheduling + dead URL resurrection | 1 |
| 10 | Cross-agent knowledge mesh | 1-2 |
| 11 | Pipeline 3: contact mapping (replaces Vera) | 2-3 |
| 12 | Pipeline 3: verification + confidence scoring | 1-2 |
| 13 | Pipeline 1: company resolver + email patterns | 2 |
| 14 | Pipeline 1: GitHub/LinkedIn/social discovery | 2 |
| 15 | Pipeline 2: identity resolution + merge | 2-3 |
| 16 | n8n integration + custom node | 1-2 |
| 17 | Production hardening | 1-2 |

---

## What This Replaces

| Current | Replaced By |
|---------|-------------|
| Vera enrichment | Pipeline 3 (contact map) |
| people_enricher@1-4 | Single engine with federated nodes |
| searxng_worker ×2 | Engine pool, internal |
| results_bridge_daemon | Engine writes directly to PG |
| searxng_processor_v4 | Pre-search gate + AnythingLLM check |
| pipeline_watchdog | n8n error handling + health endpoint |
| Redis bridge (dead) | n8n + engine API |
| Manual search quality tracking | Search Quality Tracker (feedback → trusted domains) |

See `references/searxng-migration-path.md` for the transition plan from the current pipeline.
See `references/search-quality-tracker.md` for how to continuously improve search result quality over time.
