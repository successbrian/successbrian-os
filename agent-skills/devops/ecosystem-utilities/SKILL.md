---
name: ecosystem-utilities
description: "Universal ecosystem utilities for SuccessBrian OS — shared function library, A2A broker, file lock manager, webhook router, universal deep research engine, cross-agent pub/sub, auto knowledge bridge, unified CLI. Any agent can import these utilities. Foundation layer for all multi-agent coordination."
version: 2.1.0
author: Altair / SuccessBrianOS
tags: ["ecosystem", "utilities", "shared-library", "a2a", "broker", "webhook", "deep-research", "universal"]
references:
  - Ecosystem Data Topology: references/ecosystem-data-topology.md (local vs remote Postgres split + revenue-scan table map + knowledge_bridge schema, Aug 13 2026)
  - Procurement Pipeline: references/procurement-pipeline.md (Aug 2026 — inventory→targets→scrapers→pricing, COALESCE pitfall)
  - A2A broker: /home/dealsdesk/scrapers/a2a_broker.py (743 lines)
  - Generalized router: /home/dealsdesk/scrapers/os_router_generalized.py (664 lines)
  - Shared function library: /home/dealsdesk/scripts/lib/ (6 modules)
  - File lock manager: /home/dealsdesk/scripts/file_lock_manager.py (362 lines)
  - Webhook router: /home/dealsdesk/scripts/webhook_router.py (366 lines)
  - Universal deep research engine: /home/dealsdesk/scripts/deep_research_engine.py (universal, per-ecosystem config)
  - Research integration: /home/dealsdesk/scripts/research_integration.py (universal, routes to any ecosystem)
  - Deep-Research Bus Pattern (Aug 27 2026, see references/2026-08-27-deep-research-bus.md — proven end-to-end bridge-to-queue-to-picker-to-research-to-broadcast-to-digger with file paths, permissions, and pitfalls)
  - Cross-System Bus + Heartbeat-Recovery Pattern (Aug 27 2026, see references/2026-08-27-cross-system-bus-heartbeat-recovery.md — extends the bus pattern to SBOS pg_notify, AnythingLLM REST, n8n webhook, and sb_os.activity_log; documents the heartbeat_at + 15min supervisor reset from the Gemini architectural verdict)
  - Cross-Agent Pub/Sub: /home/dealsdesk/scripts/cross_agent_pubsub.py (built on a2a_broker LISTEN/NOTIFY)
  - Auto-Knowledge Bridge: /home/dealsdesk/scripts/auto_knowledge_bridge.py (db_connect + a2a_send + AnythingLLM)
  - Unified CLI: /home/dealsdesk/bin/dealsdesk (status, ingest, queue, a2a, research, bridge, health, agents, metrics)
  - Substack Editorial Engine: references/substack-editorial-engine.md (revenue-weighted scoring, UTM injection, conversion feedback loop)
  - OS Publishing Director: references/publishing-director.md (centralized Substack + Medium publishing, CTA injection, AEO/SEO formatting, unified content queue)
  - Universal Refactoring Pattern: references/universal-refactoring.md (Oliabo-specific → ecosystem-wide, schema migration, connection pool management)
  - Gemini Grounding Infrastructure: references/gemini-grounding-infrastructure.md (3-tier Vera worker, search queue, quota tracking, DDGS web search)
  - Faster Altair one-command tools: references/faster-altair-tooling.md (sbos_intake.py, altair_preflight.sh, sbos_status.py, auto_research.py — dedup/status/preflight/note-routing; incl. high_volume_work_queue sequence-ownership gotcha, Sep 15 2026)
  - Python sys.path for Ecosystem Scripts: references/python-syspath-import-pattern.md (lib/ package import path resolution when writing companion scripts outside lib/)
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem Utilities — SuccessBrian OS

Universal tools that any ecosystem agent can import and use. These are the foundation layer for all multi-agent coordination.

## Shared Function Library (`/home/dealsdesk/scripts/lib/`)

A Python package with reusable functions any agent can import:

```python
from lib import db_connect, atomic_write, a2a_send, log_event, retry_with_backoff, validate_schema
```

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| `db_connect.py` | DB connection with pooling | `db_connect()`, `db_close()`, `db_execute()`, `get_pool()` |
| `atomic_write.py` | Atomic file write with locking | `atomic_write()`, `safe_write()`, `compute_hash()`, `verify_write()` |
| `a2a_send.py` | A2A hub messaging | `a2a_send()`, `a2a_broadcast()`, `a2a_poll()` |
| `log_event.py` | Structured logging | `log_event()`, `get_events()`, `ensure_log_table()` |
| `retry_with_backoff.py` | Universal retry logic | `retry_with_backoff()`, `retry_decorator()` |
| `validate_schema.py` | JSON schema validation | `validate_schema()`, `validate_strict()`, `ValidationError` |

**⚠️ PITFALL — sys.path when writing companion scripts outside `lib/`**

When creating a companion script (e.g., a writeback script at `/home/dealsdesk/scripts/_wb.py`) that imports from `lib/`, use `sys.path.insert(0, SCRIPT_DIR)` where `SCRIPT_DIR` is the script's own directory (`/home/dealsdesk/scripts`).
Do NOT use `os.path.join(SCRIPT_DIR, '..')` — that goes one level too high (`/home/dealsdesk`) and `lib/` won't be found.
If the script lives INSIDE `lib/` (e.g., `lib/librarian.py`), then `os.path.join(SCRIPT_DIR, '..')` is correct because SCRIPT_DIR is `lib/`.
See `references/python-syspath-import-pattern.md` for the full rule and debugging checklist.

## Pricing Engine Micro-Service (`/home/successbrian/scripts/pricing_engine.py`)

Dynamic LLM inference pricing and power guard engine that calculates cost-per-request based on model power usage, latency, hardware amortisation, and electricity rates, while enforcing a 650W server power ceiling via IPMI monitoring. Exposes a `calculate_request_price` function for use by dispatcher APIs or routers, and logs usage to a billing table.

**Key Features:**
- Looks up model-specific power watts and average latency from PostgreSQL `model_specs` table.
- Computes base cost per second: hardware amortisation + energy cost.
- Applies user‑configured markup (default 200% → 3× cost).
- Monitors real‑time server power draw via IPMI; if draw ≥ 620 W, applies a surge multiplier (1.5×) to throttle usage near the 650W ceiling.
- Logs each request’s user, model, and price to `usage_billing` for invoicing or charge‑back.
- Includes helper `log_request_usage` to persist transactions.

**Usage Example:**
```python
price_info = calculate_request_price('70B_LLM_TP2')
# price_info dict contains: model, latency_sec, base_cost_usd, price_usd, price_per_1k_usd, current_server_power_w, power_throttled
```

## A2A Message Broker (`/home/dealsdesk/scrapers/a2a_broker.py`)

PostgreSQL-based publish/subscribe message queue. Any agent can publish to a topic and subscribe.

**Topics:** intel, reflections, tasks, alerts, fleet-status

**CLI:**
```bash
python3 a2a_broker.py publish --topic intel --message "..." --source altair
python3 a2a_broker.py subscribe --agent oliabo-lead --topics intel,tasks
python3 a2a_broker.py fleet-status
python3 a2a_broker.py register --name dealsdesk --type vp
```

**Tables:** `a2a_topics`, `a2a_subscriptions`, `a2a_messages`, `a2a_agents`, `a2a_fleet_status` — all in `public` schema.

## Generalized OS Ingester/Router (`/home/dealsdesk/scrapers/os_router_generalized.py`)

Configurable routing rules per ecosystem. Any agent dumps JSON → ingester picks it up → classifies → routes to correct agent → unclassified → review queue.

**CLI:**
```bash
python3 os_router_generalized.py init --ecosystem my-ecosystem
python3 os_router_generalized.py ingest --ecosystem my-ecosystem --data '{"type":"lead",...}'
python3 os_router_generalized.py route --ecosystem my-ecosystem
python3 os_router_generalized.py fleet --ecosystem my-ecosystem
python3 os_router_generalized.py verify --data '{"claim":"..."}'
```

## File Lock Manager (`/home/dealsdesk/scripts/file_lock_manager.py`)

Advisory file locking for shared skill files. Prevents concurrent overwrite.

**CLI:**
```bash
python3 file_lock_manager.py lock <path>
python3 file_lock_manager.py unlock <path>
python3 file_lock_manager.py status <path>
python3 file_lock_manager.py force-release <path>
python3 file_lock_manager.py list
```

## Webhook Router (`/home/dealsdesk/scripts/webhook_router.py`)

Generic webhook receiver that classifies payloads and routes to the correct agent/ecosystem.

**Supported sources:** FlexiFunnels, Substack, YouTube, RSS, Systeme.io, Jawa.gg, custom

**CLI:**
```bash
python3 webhook_router.py start --port 8081
python3 webhook_router.py test --source flexifunnels --payload '{"name":"..."}'
python3 webhook_router.py routes
python3 webhook_router.py stats
```

## Universal Deep Research Engine (`/home/dealsdesk/scripts/deep_research_engine.py`)

A universal deep research engine that any ecosystem income stream can configure and use. Not tied to Oliabo — each ecosystem defines its own research targets.

**Per-Ecosystem Configuration:**
```python
from deep_research_engine import DeepResearchEngine

# Configure for any ecosystem
engine = DeepResearchEngine(ecosystem="oliabo")  # or "dealsdesk", "content_factory", etc.
results = engine.run_full_cycle()
```

**Three ecosystems configured out of the box:**
| Ecosystem | Purpose |
|-----------|---------|
| `oliabo` | Health & wellness lead generation |
| `dealsdesk` | Hardware pricing & deal research |
| `content_factory` | Content strategy & viral topic discovery |

**Four Research Pillars (universal):**
1. **Competitor content analysis** — messaging themes, claims, gaps, sentiment, engagement
2. **Content opportunity discovery** — trending topics with low competition per ecosystem
3. **Market signal extraction** — emerging trends before they peak
4. **Keyword gap research** — keywords competitors rank for that we don't

**CLI:**
```bash
python3 deep_research_engine.py cycle --ecosystem oliabo
python3 deep_research_engine.py competitor --ecosystem dealsdesk --urls "https://..."
python3 deep_research_engine.py opportunities --ecosystem oliabo --limit 20
python3 deep_research_engine.py signals --ecosystem oliabo --limit 10
python3 deep_research_engine.py gaps --ecosystem oliabo --limit 20
python3 deep_research_engine.py init     # Initialize tables in public schema
python3 deep_research_engine.py ecosystems  # List configured ecosystems
```

**Database Tables (public schema):**
| Table | Purpose |
|-------|---------|
| `research_sessions` | Research cycle tracking |
| `research_competitor_content` | Competitor content analysis results |
| `research_content_opportunities` | Trending content opportunities |
| `research_market_signals` | Emerging market signals |
| ` `research_keyword_gaps` | Keyword gap opportunities |
| `research_integration_log` | Integration action log |

**Key Design Decisions:**
- Tables are in `public` schema (not `altair`) so any OS user can query them
- Uses `db_connect()` and `db_close()` from shared function library for connection pool management
- Connection pool exhaustion is handled by batching inserts and using `db_close()` instead of `conn.close()`
- A2A broker and knowledge bridge calls are best-effort (wrapped in try/except) — pipeline doesn't crash if hub is unavailable
- Cron script at `/home/dealsdesk/scripts/deep_research_cron.sh` runs every 6 hours

**⚠️ PITFALL — `conn.close()` vs `db_close()` for Connection Pool Management**

The `db_connect()` function returns connections from a pool. Using `conn.close()` directly does NOT return the connection to the pool — it closes the underlying socket. This exhausts the pool after a few iterations.

**Always use `db_close(conn)` instead of `conn.close()`:**
```python
# WRONG — exhausts the connection pool
conn = db_connect()
cur = conn.cursor()
cur.execute("SELECT ...")
conn.close()  # Closes the socket, doesn't return to pool

# CORRECT — returns the connection to the pool
conn = db_connect()
cur = conn.cursor()
cur.execute("SELECT ...")
db_close(conn)  # Returns connection to pool for reuse
```

**⚠️ PITFALL — Schema Mismatch: Tables Created in Wrong Schema**

The `db_connect()` pool sets `search_path TO "$user", public` but `current_schema()` may return `altair` depending on the role. Tables created without explicit schema prefix go into the `altair` schema, not `public`.

**Fix:** Set search_path explicitly in `init_research_tables()` or use `SET search_path TO public, altair` at the start of each session. Always reference tables with `public.` prefix in cross-schema queries.

**⚠️ PITFALL — A2A Send Signature Mismatch**

The `a2a_send()` function signature is `a2a_send(target_agent, message, source_agent, timeout)`. It does NOT accept a `body` keyword argument. Passing `body=...` causes a TypeError.

```python
# WRONG
a2a_send("all", "source", "message", body=payload)

# CORRECT
a2a_send("all", {"source": "source", "message": "message", "payload": payload})
```

**⚠️ PITFALL — log_event Schema Mismatch**

The `log_event()` function inserts into `system_operations_log` with columns `source`, `action`, `status`, `detail`. But the actual table has columns `subsystem`, `action_type`, `status`, `payload`. The function will fail with `column "source" does not exist`.

**Workaround:** Use direct SQL INSERT with correct column names, or wrap `log_event()` calls in try/except to prevent pipeline crashes.

## OS Publishing Director (`/home/dealsdesk/scripts/os_publishing_director.py`)

Centralized publishing engine that manages posting to Substack and Medium. VP agents drop raw Markdown into `os_content_queue`; the OS handles all strategy, formatting, and platform-specific publishing.

**Architecture:**
```
[ Agent drops raw Markdown via A2A ]
        │
        ▼
  webhook_router.py (content:ready route)
        │
        ▼
  os_content_queue (public schema)
        │
        ▼
  os_publishing_director.py (scheduled via cron)
        │
        ├──► Apply AEO/SEO formatting (FAQ blocks, schema markup, headers)
        ├──► Inject dynamic CTA based on offer_performance_matrix EPC
        ├──► Inject UTM tags into all outbound links
        ├──► Publish to Substack (primary)
        └──► Publish to Medium (syndication with canonicalUrl → Substack)
```

**Key Design Decisions:**
- Agents don't need to know strategies — they just drop raw Markdown. The OS handles CTA placement, SEO formatting, and UTM tagging centrally.
- Medium gets `canonicalUrl` pointing to Substack — drives traffic to your primary platform without duplicate content penalties.
- Revenue-weighted CTAs — the highest-EPC offer's CTA block is automatically appended.
- AEO formatting is automatic — FAQ blocks, schema markup, and meta descriptions are generated from the content, not the agent.

**Unified Content Queue (`public.os_content_queue`):**
| Column | Purpose |
|--------|---------|
| `content_id` | Auto-incrementing primary key |
| `source_agent` | Which agent submitted the content |
| `target_ecosystem` | The ecosystem this content targets (oliabo, dealsdesk, etc.) |
| `raw_markdown` | The raw Markdown content from the agent |
| `suggested_title` | Title proposed by the agent |
| `seo_keywords` | Keywords passed from the content factory |
| `status` | queued → formatting → published → failed |
| `publish_to_substack` | Whether to publish to Substack |
| `publish_to_medium` | Whether to publish to Medium |
| `created_at` | When the content was queued |

**Publishing Director CLI:**
```bash
# View the publishing queue
dealsdesk publishing queue

# Run a publishing cycle (pulls queued content, applies formatting + UTM, publishes)
dealsdesk publishing run

# Publish specific content to a platform
dealsdesk publishing publish --content-id 1 --platform both

# Track published URLs
dealsdesk publishing track --content-id 1 --substack-url https://substack.com/p/xxx --medium-url https://medium.com/p/yyy
```

**⚠️ PITFALL — Separate Transform Functions for Different Regex Group Counts**

The UTM injector uses two separate regex patterns with different capture group counts:
- Markdown links `[text](url)` — 2 groups (group 1 = text, group 2 = url)
- Bare URLs `https?://...` — 1 group (group 1 = url)

Using a single `transform_link` function that references `match.group(2)` and `match.group(3)` will crash with `IndexError: no such group` for bare URLs.

**Fix:** Use separate transform functions for each pattern:
```python
def transform_markdown_link(match):
    link_text = match.group(1)  # Markdown link text
    url = match.group(2)        # Markdown link URL
    ...

def transform_bare_url(match):
    url = match.group(1)  # Bare URL
    ...
```

**⚠️ PITFALL — Medium canonicalUrl for SEO Syndication**

When publishing the same content to both Substack and Medium, Medium's `canonicalUrl` parameter must point to the Substack URL. This tells search engines that Substack is the canonical source, preventing duplicate content penalties while still getting Medium's audience reach.

**Medium API call pattern:**
```python
# Medium REST API — canonicalUrl points to Substack
requests.post(
    f"https://api.medium.com/v1/users/{MEDIUM_USER_ID}/posts",
    headers={"Authorization": f"Bearer {MEDIUM_ACCESS_TOKEN}"},
    json={
        "title": title,
        "contentFormat": "markdown",
        "content": content,
        "canonicalUrl": substack_url,  # ← Critical for SEO
        "tags": keywords
    }
)
```

**⚠️ PITFALL — Webhook Router Connection Pool Exhaustion**

The knowledge bridge (`auto_knowledge_bridge.py`) opens many database connections in a loop. When called from the research integration pipeline, it can exhaust the connection pool, causing subsequent DB operations to fail.

**Fix:** Wrap knowledge bridge calls in try/except in the integration pipeline so the core research flow isn't blocked. The knowledge bridge is a nice-to-have feature — the pipeline should work even if it's temporarily unavailable.

## Webhook Router — Content-Ready Route

The webhook router now includes a `content:ready` route that routes to the OS Publishing Director. When any agent drops content via A2A broker with topic `intel.content.ready`, the webhook handler inserts it into `os_content_queue` for the Publishing Director to process.

**Route:** `content:ready` → `os-publishing-director`

**Handler:** `content_ready_handler` in `webhook_router.py` — parses `ecosystem`, `title`, `markdown`, `keywords` from payload and inserts into `os_content_queue`.

**Agent Drop Pattern:**
```python
# How an agent drops content for the OS to handle
broker.publish(
    topic="intel.content.ready",
    payload={
        "ecosystem": "oliabo",
        "title": "Glutathione vs. Traditional Supplements",
        "markdown": draft_body,
        "keywords": ["cellular health", "bioavailability"]
    }
)
```

## Webhook Router — Substack Conversion Route

The webhook router now includes a `substack:conversion` route that routes to the `os-editor` agent. When FlexiFunnels/Systeme.io fires a conversion webhook with `utm_source=substack`, the handler extracts `utm_content` (offer_id), updates the `offer_performance_matrix`, and recalculates EPC and weight multipliers automatically.

**Route:** `substack:conversion` → `os-editor`

**Handler:** `substack_conversion_handler` in `webhook_router.py` — parses `offer_id`, `clicks`, `conversions`, `revenue` from payload and calls `update_offer_performance()`.

## UTM Injector (`/home/dealsdesk/scripts/lib/substack_utm_injector.py`)

Automatically rewrites all external links in Substack draft content to inject tracking tags before publishing.

**Rules:**
- Appends `?utm_source=substack&utm_medium=newsletter&utm_campaign={draft_id}&utm_content={offer_id}` to all external links
- Preserves internal anchors (`#section`), mailto/tel links, and non-HTTP URLs
- Skips already-UTM-tagged links (avoids double-tagging)
- Handles both Markdown links `[text](url)` and bare URLs `https://...`

**Usage:**
```python
from lib.substack_utm_injector import inject_utm_tags

result = inject_utm_tags(
    body_markdown=content,
    draft_id=42,
    offer_id="oliabo",
)
# result["body_with_utm"] — content with UTM tags injected
# result["links_injected"] — count of links tagged
# result["links_skipped"] — count of links preserved (internal, mailto, already-tagged)
```

## Research Integration (`/home/dealsdesk/scripts/research_integration.py`)

Universal research integration that routes findings to the A2A broker and content factory for any ecosystem. Handles A2A broker failures gracefully (best-effort, doesn't crash pipeline).

**CLI:**
```bash
python3 research_integration.py full-cycle --ecosystem oliabo
python3 research_integration.py full-cycle --ecosystem all
python3 research_integration.py ecosystem oliabo
python3 research_integration.py opportunities --ecosystem oliabo --limit 10
python3 research_integration.py signals --ecosystem oliabo --limit 5
python3 research_integration.py gaps --ecosystem oliabo --limit 10
python3 research_integration.py init
python3 research_integration.py ecosystems
```

**Integration Pattern:**
```
Deep Research → Content Factory (batch JSON) → A2A Broker (market signals, best-effort) → Knowledge Bridge
     ↓
  research_integration.py routes findings to:
  - Content factory (ecosystem-specific JSON batch files in /home/dealsdesk/scrapers/research_batches/)
  - A2A broker (market signals, best-effort — handles 404 gracefully)
  - Knowledge bridge (auto-post findings for cross-agent learning)
```

**⚠️ PITFALL — Webhook Router Connection Pool Exhaustion**

The knowledge bridge (`auto_knowledge_bridge.py`) opens many database connections in a loop. When called from the research integration pipeline, it can exhaust the connection pool, causing subsequent DB operations to fail.

**Fix:** Wrap knowledge bridge calls in try/except in the integration pipeline so the core research flow isn't blocked. The knowledge bridge is a nice-to-have feature — the pipeline should work even if it's temporarily unavailable.

## Substack Publishing Gateway

Substack lacks an official public posting API. Two methods for publishing:

**Option A (Python Session Token API):** Use session cookies (`substack.sid`) via Python `requests` to submit draft posts to Substack's internal API endpoints (`https://YOUR_SUBSTACK.substack.com/api/v1/posts`).

**Option B (Playwright Headless Automation):** Run a lightweight headless Playwright script on K11/VPS to log in, paste formatted Markdown, assign the proper Substack Section, and hit Publish.

## Webhook Router — Substack Conversion Route

The webhook router now includes a `substack:conversion` route that routes to the `os-editor` agent. When FlexiFunnels/Systeme.io fires a conversion webhook with `utm_source=substack`, the handler extracts `utm_content` (offer_id), updates the `offer_performance_matrix`, and recalculates EPC and weight multipliers automatically.

**Route:** `substack:conversion` → `os-editor`

**Handler:** `substack_conversion_handler` in `webhook_router.py` — parses `offer_id`, `clicks`, `conversions`, `revenue` from payload and calls `update_offer_performance()`.

## Research Integration (`/home/dealsdesk/scripts/research_integration.py`)

Universal research integration that routes findings to the A2A broker and content factory for any ecosystem.

**CLI:**
```bash
python3 research_integration.py full-cycle --ecosystem oliabo
python3 research_integration.py full-cycle --ecosystem all
python3 research_integration.py ecosystem oliabo
python3 research_integration.py opportunities --ecosystem oliabo --limit 10
python3 research_integration.py signals --ecosystem oliabo --limit 5
python3 research_integration.py gaps --ecosystem oliabo --limit 10
python3 research_integration.py init
python3 research_integration.py ecosystems
```

**Integration Pattern:**
```
Deep Research → Content Factory (batch JSON) → A2A Broker (market signals) → Knowledge Bridge
     ↓
  research_integration.py routes findings to:
  - Content factory (ecosystem-specific JSON batch files in /home/dealsdesk/scrapers/research_batches/)
  - A2A broker (market signals, best-effort — handles 404 gracefully)
  - Knowledge bridge (auto-post findings for cross-agent learning)
```

## Cross-Agent Pub/Sub (`/home/dealsdesk/scripts/cross_agent_pubsub.py`)

Built directly on top of the `a2a_broker.py` PostgreSQL `LISTEN`/`NOTIFY` bus.
Do NOT build a second messaging queue.

**Standardized topic naming:**
- `intel.{category}` — e.g., `intel.pricing`, `intel.market_signal`, `intel.video_intel`
- `task.{agent_id}` — e.g., `task.dealsdesk`, `task.oliabo-lead`
- `system.{action}` — e.g., `system.alert`, `system.maintenance`

**Functions:**
- `publish(topic, sender, subject, body)` — PostgreSQL NOTIFY
- `subscribe(agent_name, topics, timeout)` — LISTEN/NOTIFY generator
- `get_unread_messages(agent_name, topic)` — fallback polling
- `mark_read(agent_name, message_id)` — mark messages read
- `publish_intel(category, sender, subject, body)` — convenience for intel topics
- `publish_task(agent_id, sender, subject, body)` — convenience for task topics
- `publish_alert(sender, subject, body)` — convenience for system alerts

**CLI:**
```bash
python3 cross_agent_pubsub.py publish intel.pricing --sender dealsdesk --subject "GPU spike"
python3 cross_agent_pubsub.py subscribe --agent oliabo-lead --topic intel.pricing
python3 cross_agent_pubsub.py stats --topic intel.pricing
python3 cross_agent_pubsub.py topics
```

## Auto-Knowledge Bridge (`/home/dealsdesk/scripts/auto_knowledge_bridge.py`)

Wires the knowledge bridge to `db_connect` and `a2a_send` from the shared function library.
High-impact research signals auto-post to knowledge bridge and sync Markdown summaries to AnythingLLM.

**Functions:**
- `post_research_finding(finding_type, data, urgency, target)` — post findings to knowledge bridge
- `post_market_signal(signal_type, description, impact, timeframe)` — post market signals
- `auto_post(source, event, data, urgency)` — auto-post any significant event
- `sync_to_anythingllm(workspace_id, collection)` — sync Markdown summaries to AnythingLLM
- `get_bridge_stats()` — bridge statistics
- `get_unsynced_count()` — count unsynced entries

**CLI:**
```bash
python3 auto_knowledge_bridge.py post content_opportunity --data '{"topic":"intermittent fasting"}'
python3 auto_knowledge_bridge.py signal --type trend --description "Rising gut health demand" --impact high
python3 auto_knowledge_bridge.py sync --workspace 8
python3 auto_knowledge_bridge.py auto --source oliabo-deep-research --event research_complete --data '{"videos":10}'
python3 auto_knowledge_bridge.py stats
```

## Unified CLI (`/home/dealsdesk/bin/dealsdesk`)

Single entry-point to monitor and control the ecosystem. Built on shared function library (db_connect, a2a_send, log_event).

**Commands:**
| Command | Description |
|---------|-------------|
| `dealsdesk status` | Fleet status, systemd, DB, A2A, cron, AnythingLLM |
| `dealsdesk ingest <url>` | Trigger one-off video or RSS extraction |
| `dealsdesk queue` | View pending items in os_review_queue |
| `dealsdesk a2a <topic> <message>` | Publish message to A2A broker |
| `dealsdesk research` | Run deep research cycle |
| `dealsdesk bridge` | Sync knowledge bridge to AnythingLLM |
| `dealsdesk health` | Check all system health |
| `dealsdesk agents` | List registered agents and topics |
| `dealsdesk metrics` | Show ecosystem metrics |
| `dealsdesk logs <service>` | View service logs |
| `dealsdesk restart <service>` | Restart a systemd service |
| `dealsdesk substack queue` | View pending drafts and offer weightings |
| `dealsdesk substack force-publish` | Force publish the top draft |
| `dealsdesk substack track-conversion --offer <id> --clicks N --conversions N --revenue X` | Track a Substack conversion |
| `dealsdesk substack update-weight --offer <id> --weight N` | Manually update offer weight |
| `dealsdesk publishing queue` | View the unified content publishing queue |
| `dealsdesk publishing run` | Run a publishing cycle (format + UTM + publish) |
| `dealsdesk publishing publish --content-id N --platform both` | Publish specific content to Substack/Medium |
| `dealsdesk publishing track --content-id N --substack-url URL --medium-url URL` | Track published URLs |

## Automated Scheduling

Deep research runs every 6 hours via cron job `deep-research` (runs at 00:00, 06:00, 12:00, 18:00 daily).

```bash
crontab -l  # View all ecosystem cron jobs
```

The cron script is at `/home/dealsdesk/scripts/deep_research_cron.sh`.

## Build Pattern (Tier 1 → Tier 2 → Tier 3)

### Tier 1 — Foundation
1. Shared Function Library (`/home/dealsdesk/scripts/lib/`) — every agent imports it
2. File Lock Manager — prevents concurrent overwrite
3. Webhook Router — unifies incoming data flows

### Tier 2 — Coordination
4. Cross-Agent Pub/Sub — built on existing a2a_broker LISTEN/NOTIFY (never build a second queue)
5. Auto-Knowledge Bridge — wires to db_connect + a2a_send, syncs to AnythingLLM
6. Unified CLI — single entry-point for ecosystem control

### Tier 3 — Intelligence
7. Auto-Knowledge Bridge (auto-posting)
8. Universal Data Validator
9. Cross-Ecosystem Health Dashboard

### Redis→A2A Migration Pattern (Added Aug 10, 2026)

When two agents communicate via Redis pub/sub bridge, check if A2A can replace it before maintaining the Redis infrastructure. A2A already handles message send, queueing, and delivery — a Redis bridge is redundant plumbing.

**Migration steps:**
1. Verify both agents are registered on the A2A hub
2. Test direct A2A messaging: `curl -X POST "http://<a2a-hub>:18087/" -d '{"jsonrpc":"2.0","method":"message/send","params":{"from":"agent1","to":"agent2","content":"test"},"id":1}'`
3. If `sent: true`, A2A works — proceed with Redis removal
4. Stop and disable: `sudo systemctl stop redis-bridge redis-server redis-inbox-a2a-bridge`
5. Remove unit files: `rm /etc/systemd/system/redis*`
6. Reload: `sudo systemctl daemon-reload`
7. Verify port closed: `ss -tlnp | grep 6379` (should return nothing)

**Case study (Aug 10):** Altair↔DealsDesk had `redis-bridge.service`, `redis-server.service`, and `redis-inbox-a2a-bridge.py` — three services maintaining a bridge that A2A already natively provides. All three were removed. A2A test message confirmed delivery in under 1 second.

### Ecosystem Node Registry via inv_builds (Added Aug 10, 2026)

Track all ecosystem nodes through `ecosystem_central.public.inv_builds` with:
- `build_stage = 'DEPLOYED'`
- `is_active_utility = true`
- `spec_json` for CPU/RAM/disk/GPU specs
- `assigned_workloads` JSONB array for workload tracking
- `notes` for migration status and blockers

```sql
INSERT INTO inv_builds (build_name, status, build_stage, is_active_utility, spec_json, assigned_workloads, notes)
VALUES (
  'node-name',
  'PENDING_DRIVE',  -- or READY, PENDING_INSTALL, ACTIVE
  'DEPLOYED',
  true,
  '{"cpu":"...","ram":"...","disk":"...","gpu":"...","form":"...","model":"..."}',
  '[{"workload":"...","components":["..."],"source":"K11-Alpha"}]',
  'Notes about blockers, upgrades needed, etc.'
);
```

**Common status values:** READY, PENDING_DRIVE (needs SSD), PENDING_INSTALL (needs OS), ACTIVE, PENDING_RAM (needs memory upgrade).

**Query all nodes:** `SELECT build_name, status, spec_json->>'ram' as ram, assigned_workloads->0->>'workload' as primary_workload FROM inv_builds WHERE is_active_utility = true ORDER BY id;`

**Inventory database for SSDs:** `SELECT id, notes, status FROM inv_inventory WHERE notes ILIKE '%ssd%' OR notes ILIKE '%nvme%' AND status = 'available';`
- Never build a second messaging queue — build on existing infrastructure
- Each new tool must be orthogonal and compose with existing tools
- Respect existing architecture patterns when greenlighting new tiers
- Use `sudo` for systemd operations requiring root
- PostgreSQL access (verified Aug 10, 2026): `postgres` for calendar schema, `altair` for knowledge_bridge table, `successbrian` for agent_dreams and most public schema tables. Use `-U postgres` for `calendar.effective_day` queries.
- Never expose API keys, tokens, or credentials — use `[REDACTED]`
- A2A broker uses functional API (not class-based): `from a2a_broker import publish, subscribe`
- knowledge_bridge urgency constraint: `routine` / `important` / `critical` allowed (`normal` fails) — verified Aug 13 2026
- knowledge_bridge columns (`altair` schema, owner `postgres`): `sender`, `target`, `subject`, `body`, `urgency`, `created_at`, `read_at` (verified Aug 13 2026). `memory_writer` can SELECT+INSERT.
- JSONB unnest: use `jsonb_array_elements_text()` not `unnest()`

### Universal Refactoring Pattern — Agent-Specific → Ecosystem-Wide

When a module starts as Oliabo-specific but the pattern is reusable across all income streams, refactor it into a universal tool. This is the preferred approach — don't duplicate logic per agent.

**Pattern:**
1. Identify the agent-specific module (e.g., `oliabo_deep_research.py`)
2. Extract the core logic into a universal engine with per-ecosystem config
3. Move tables from `altair` schema to `public` schema so any OS user can query them
4. Replace agent-specific CLI with a universal CLI that accepts `--ecosystem` parameter
5. Update cron scripts to use the universal engine path
6. Drop the old agent-specific files
7. Grant SELECT permissions to `successbrian` on all new public schema tables

**Example — Deep Research Refactor:**
```
Before: /home/dealsdesk/scrapers/oliabo_deep_research.py (Oliabo-only, altair schema)
After:  /home/dealsdesk/scripts/deep_research_engine.py (universal, public schema, per-ecosystem config)
```

**Example — Publishing Director Refactor:**
```
Before: Substack-only editorial engine (os_substack_editor.py)
After:  OS Publishing Director (os_publishing_director.py) — Substack + Medium, unified content queue
```

### Schema Migration Pattern — Moving Tables Between Schemas

When tables need to move from `altair` schema to `public` schema for cross-user access:

```sql
-- 1. Create table in public schema
CREATE TABLE public.new_table (...);

-- 2. Copy data
INSERT INTO public.new_table SELECT * FROM altair.old_table;

-- 3. Grant permissions
GRANT ALL ON public.new_table TO successbrian;
GRANT SELECT ON public.new_table TO successbrian;

-- 4. Drop old table
DROP TABLE altair.old_table;

-- 5. Verify
SELECT count(*) FROM public.new_table;
```

**⚠️ PITFALL — search_path Mismatch**

The `db_connect()` pool sets `search_path TO "$user", public` but `current_schema()` may return `altair` depending on the role. Tables created without explicit schema prefix go into the `altair` schema, not `public`.

**Fix:** Set search_path explicitly in `init_research_tables()` or use `SET search_path TO public, altair` at the start of each session. Always reference tables with `public.` prefix in cross-schema queries.

### JSONB unnest in PostgreSQL
`unnest()` does NOT work on JSONB columns. Use `jsonb_array_elements_text()` instead:
```sql
-- WRONG:
SELECT unnest(messaging_themes) FROM research_competitor_videos;
-- CORRECT:
SELECT jsonb_array_elements_text(messaging_themes) FROM research_competitor_videos;
```

### knowledge_bridge column names (CORRECTED Aug 27 2026)
The `knowledge_bridge` table is `public.knowledge_bridge` (NOT `altair.knowledge_bridge` — that table does not exist; do not assume it). Owner: `successbrian`. Columns: `id`, `source_agent`, `target_agent`, `message`, `urgency`, `created_at`. Earlier notes that claim columns `sender`/`target`/`subject`/`body` are WRONG — those were either for a different table, a different schema, or never verified. The Aug 13 2026 verification got the schema wrong. Verified live Aug 27 2026 via `\d public.knowledge_bridge`. `memory_writer` has INSERT+SELECT+UPDATE+DELETE (granted Aug 27); `successbrian` is the owner with full perms. Always `\d` the table before trusting a memory note.

### knowledge_bridge as a bus for fleet-wide queues (added Aug 27 2026)
The bridge table isn't just for chat — it's the canonical bus for any fleet-wide queue. Pattern proven with the deep-research loop:

1. Any agent writes a row with `target_agent = '<queue-name>'` (e.g. `research-queue`, `pricing-queue`, `lead-review-queue`).
2. A dedicated hook cron (e.g. `fleet-research-hook.py`, every 5 min) SELECTs unprocessed rows where `target_agent=<queue-name>`, processes them, then UPDATEs the row with a `[consumed -> entity-id=N]` tag in the message to make the hook idempotent.
3. The hook INSERTs into the structured table (e.g. `public.deep_research_ideas`).
4. Workers consume from the structured table. Findings get broadcast back via another row in the same bridge (e.g. `target_agent='all'` for fleet-wide, `target_agent='dealsdesk'` for theme-targeted).

Why this works: every agent already has the bridge connection. No new tool, no new permission path, no new infra. Just a tagged row. The hook keeps the structured table clean and the bridge idempotent. See `contribute-research-idea` skill for the canonical example with end-to-end verification.

### research-broadcast pattern (added Aug 27 2026)
After deep research produces an outcome in `deep_research_ideas.outcome`, the findings sit invisible to the fleet. `research-broadcaster.py` (every 15 min cron) reads outcomes not yet tagged `[BROADCAST id=YYYYMMDD]` and:
1. Pushes a 1-line summary to `knowledge_bridge` with `target_agent='all'`
2. Pushes a "DEEPER DIGGING REQUEST" to the theme's domain agent
   (`match_buyers_sellers`→dealsdesk, `efficiency_improvement`→lyra,
   `ai_automation_revenue`→lyra, `new_customers`→meghan, etc.)
3. Tags the outcome with `[BROADCAST id=YYYYMMDD]` so re-runs are idempotent

The cron must run as a `no-agent` script (zero LLM tokens) — the SQL logic is deterministic. The cron path is `~/.hermes/scripts/research-broadcaster.py` (not the workspace path). Pattern: `hermes cron` tool, `no_agent=True`, `script=<filename>`.

### A2A broker functional vs class API
The `a2a_broker.py` uses a functional API (standalone functions), not a class-based API. Import functions directly:
```python
from a2a_broker import publish, subscribe, create_topic, register_agent
# NOT: from a2a_broker import A2ABroker
```

### knowledge_bridge urgency constraint
The `urgency` column has a CHECK constraint: `routine`, `important`, or `critical` are allowed. `normal` will fail with constraint violation. (Earlier notes claimed only routine/important — `critical` is also valid.)

### research_batches directory
The research integration writes batch JSON files to `/home/dealsdesk/scrapers/research_batches/`. This directory must exist before the integration runs. The `route_opportunities_to_content_factory()` function creates it automatically, but manual runs should ensure it exists first.

### Hermes File Format Parsing (Sep 2026)
- **Problem**: When using Hermes tools like `read_file` or `terminal` to read deliberation output files (`tasks.json`, `disagreements.md`, `for_gamma.json`), the content is returned with line number prefixes in the format `LINE_NUM|CONTENT` (e.g., `1|[{\n2|  {\n3|    "id": 1,`). This format prevents direct JSON parsing and requires special handling.
- **Fix**: To extract the actual content, split each line on the first pipe character (`|`) and take the second part. For JSON files, parse the resulting string as JSON. Example Python code:
  ```python
  def parse_read_file_result(result):
      """
      Parse the output from Hermes read_file tool which includes line number prefixes.
      
      Args:
          result: Dictionary returned by read_file tool with "content" key
          
      Returns:
          String with line number prefixes removed
      """
      if not result or "content" not in result:
          return ""
      
      lines = result["content"].strip().split('\n')
      content_lines = []
      
      for line in lines:
          if '|' in line:
              # Split on first pipe only to preserve content that might contain pipes
              parts = line.split('|', 1)
              if len(parts) == 2:
                  content_lines.append(parts[1])
              else:
                  # Malformed line, keep as-is
                  content_lines.append(line)
          else:
              # No pipe found, keep line as-is
              content_lines.append(line)
      
      return '\n'.join(content_lines)
  
  # Example usage for parsing deliberation JSON files:
  # tasks_result = read_file(path="/home/successbrian/deliberations/tasks.json")
  # tasks_content = parse_read_file_result(tasks_result)
  # tasks_data = json.loads(tasks_content)
  ```
- **Context**: Discovered during Sep 6, 2026 session when attempting to analyze deliberation output from `run_all_deliberation.py`. This format appears to be specific to how the Hermes tools return file content for certain file types.

## File Layout

```
/home/dealsdesk/scrapers/
├── a2a_broker.py              # A2A message broker (publish/subscribe)
├── os_router_generalized.py   # Generalized ingester/router
├── oliabo_deep_research.py    # Deep research module
├── research_integration.py    # Research → A2A + content factory integration
├── research_batches/          # Batch files for content factory input
│   ├── latest_opportunities.json
│   └── latest_keyword_gaps.json

/home/dealsdesk/scripts/
├── lib/                       # Shared function library
│   ├── __init__.py
│   ├── db_connect.py
│   ├── atomic_write.py
│   ├── a2a_send.py
│   ├── log_event.py
│   ├── retry_with_backoff.py
│   ├── validate_schema.py
│   └── substack_utm_injector.py  # UTM injection & link transformer
├── deep_research_engine.py    # Universal deep research engine (per-ecosystem config)
├── research_integration.py    # Universal research → A2A + content factory integration
├── os_publishing_director.py  # OS Publishing Director — centralized Substack + Medium publishing
├── os_substack_editor.py      # Substack editorial daemon (revenue-weighted scoring)
├── cross_agent_pubsub.py      # Cross-agent Pub/Sub (on a2a_broker LISTEN/NOTIFY)
├── auto_knowledge_bridge.py   # Auto knowledge bridge + AnythingLLM sync
├── file_lock_manager.py       # Advisory file locking
├── webhook_router.py          # Generic webhook receiver (content:ready, substack:conversion routes)
├── deep_research_cron.sh      # Cron script for universal deep research
└── oliabo_deep_research_cron.sh  # [DEPRECATED] Old Oliabo-specific cron script

/home/dealsdesk/bin/
└── dealsdesk                 # Unified CLI (status, ingest, queue, a2a, research, bridge, health, agents, metrics)
```