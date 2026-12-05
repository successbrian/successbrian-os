---
name: intelligence-search-engine
description: Use when designing a custom search engine.
version: 1.0.0
author: Altair / SuccessBrianOS
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Intelligence Search Engine — Custom Architecture

Replace the current SearXNG pipeline (15+ daemons, bridge, cron jobs, watchdog) with a single Python process that never gets stuck, avoids rate limits, and knows what it already knows.

## Architecture

Single binary, queue-driven, multi-engine, asyncio event loop. Internal queues. No cron jobs. No daemon chains. If the process is running, the pipeline is working.

```
Postgres (FOR UPDATE SKIP LOCKED) → Searcher Workers (N) → Engine Pool → Results → URL Dedup → Web Fetch → Content Dedup → AnythingLLM Check → Store
```

## Core Innovations (10 features)

1. **Token Bucket Rate Limiting** — per-engine budgets, auto fallthrough to next available engine
2. **Circuit Breakers** — 5 consecutive errors = 5 min pause per engine, auto-recovery
3. **Pre-Search Gate** — checks PG, AnythingLLM, search_history BEFORE querying — avoids redundant searches
4. **URL Dedup** — hash lookup against pipeline.known_urls, 80%+ skip rate after 6 months
5. **Content Dedup** — simhash/minhash, catches mirrors and syndicated content
6. **AnythingLLM Integration** — embedding similarity check before storing, enriches existing records
7. **Smart Engine Selection** — knows when to include/exclude Wikipedia, GitHub, etc. based on intent
8. **Federated Node Search** — 20 nodes × separate IPs = rate limit multiplier
9. **ML-Driven Query Generation** — Morpheus generates targeted queries for profile gaps
10. **Domain Authority Scoring** — auto-learns which domains produce signal vs noise

## Three Application Pipelines

### Pipeline 1: Company → Employee Discovery
Input: company name. Output: employee list + socials.
- Domain intelligence (hunter.io, whois, DNS)
- LinkedIn public profiles + Google dorking
- Web discovery (site:company.com team/about pages)
- GitHub org mapping (for tech companies)
- Email pattern deduction (verified via SMTP)

### Pipeline 2: Identity Resolution
Input: two person records. Output: same/different + confidence.
- Weighted scoring: phone (0.40), name (0.25), location (0.20), work (0.10), email (0.05)
- Hard evidence first: phone/email exact match = resolved immediately
- Back-propagates: when merged, all attributes enrich both records

### Pipeline 3: Automated Contact Mapping
Input: person. Output: email, phone, WhatsApp, all socials.
- holehe (100+ sites, parallel)
- Email finder (hunter.io, Google dorking, company pattern)
- Phone finder (truecaller, whitepages, Google)
- WhatsApp detection (phone registration check)
- Cross-platform handle verification (bio + location match)

## n8n Integration Pattern

Engine is a Python HTTP API. n8n is the orchestrator — triggering, chaining, routing, retry, visibility.
- Engine owns performance (token buckets, dedup, async I/O)
- n8n owns workflow (triggers, scheduling, error handling, visual monitoring)
- Custom n8n node wraps the engine API
- Brian can build pipelines via drag-and-drop

## Database Tables (new)
- pipeline.known_urls (url_hash, domain, first_seen, content_hash, times_seen)
- pipeline.content_hashes (content_hash, simhash, source_url)
- pipeline.search_history (query_hash, searched_at, new_urls_found)
- pipeline.companies (name, domain, email_pattern, employee_count)
- pipeline.company_employees (company_id, person_id, role, confidence)
- pipeline.identity_resolutions (person_a_id, person_b_id, score, tiebreaker, verdict)
- pipeline.handle_map (handle, platform, person_id, confidence)

## References
- `references/platform-scraping-map.md` — What works on each social platform
- `references/intelligence-domains.md` — Source mapping per intelligence domain
- `references/apify-integration.md` — Apify research, pricing, key actors
