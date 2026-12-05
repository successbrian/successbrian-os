---
name: altair-dashboard-api
description: "FastAPI dashboard for approvals, CEO decisions, enrichment."
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Altair Dashboard API

Strategic dashboard API providing a single HTTP/WS interface for all ecosystem metrics. Built to replace Telegram as the primary dashboard.

## Overview

**Purpose:** One place to see everything — approvals (YES/NO), Meghan's CEO decisions, lead enrichment daily counts with goal %, SearXNG-discovered leads/intel, and intel triage (DIG DEEPER / IGNORE).

**Stack:** FastAPI + asyncpg + three PostgreSQL DBs (people_unified, ecosystem_central, anythingllm)

**Deployed:** Cloudflare Tunnel (dev) → `https://bone-how-delays-mountains.trycloudflare.com`  
**Production target:** Railway + Neon/Supabase (permanent HTTPS)

## Data Sources

| Dashboard Widget | Source DB / Table | Query Pattern |
|-----------------|-------------------|---------------|
| Approvals (strategic) | `ecosystem_central.altair.approval_requests` | `WHERE status='pending' ORDER BY risk_level` |
| CEO Decisions (Meghan) | `ecosystem_central.altair.agent_dreams` | `WHERE agent_name='meghan' ORDER BY created_at DESC` |
| Lead Enrichment Daily | `people_unified.people.tasks` (enrich types) | `WHERE completed_at >= NOW()-30d GROUP BY DATE(completed_at)` |
| Goal % (daily) | `people_unified.people.tasks` | `COUNT(completed)/100*100` (target=100/day) |
| SearXNG Leads | `people_unified.people.search_discoveries` | `WHERE source ILIKE '%searxng%'` |
| SearXNG Intel (KB) | `ecosystem_central.altair.knowledge_bridge` | `WHERE sender ILIKE '%searxng%|%qwen%|%search%'` |
| SearXNG Intel (ALLM) | `anythingllm.workspace_documents` | `WHERE workspace name ILIKE '%searxng%|%intel%|%research%'` |
| Intel Triage | `ecosystem_central.altair.intel_triage` | `WHERE status='pending'` |
| Calendar (schedule) | `ecosystem_central.calendar.*` (systems/blocks/overrides/effective_day) | 4th pool via `ALTAIR_DSN`; `calendar.effective_day` = 90-day merged view |

## Income Streams Dashboard (`/api/v1/summary`)

`/api/v1/summary` now returns Brian's todo list alongside ecosystem metrics:
- `brian_todos` (int) — count of active Brian-assigned tasks
- `brian_todo_items` (List[dict]) — up to 20 most recent tasks with id, title, priority, status, target_date, goal_name, project_name, task_notes

Data source: `successbrian_os.v_brian_todos` (joins tasks → goals → projects). Requires `systemctl restart dashboard-api` after changes to main.py or queries.py.

### Pydantic V2 Gotcha (PITFALL — Sep 13)

`brian_todo_items: List[dict]` in `DashboardSummary` model **rejects explicit `None`** with `ValidationError: Input should be a valid list`. asyncpg returns `None` for `json_agg` when 0 rows match. The fix is DOUBLE GUARD:

1. **Model level**: `brian_todo_items: List[dict] = []` (default empty list)
2. **Main.py level**: `brian_todo_items = brian_todo_items or []` after fetching from DB

Why both? The model default catches it when constructing; the main.py guard catches it when asyncpg returns None. One or the other alone is not enough.

### Verification Script

`scripts/verify-dashboard.py` — ad-hoc verification for dashboard changes (not a test suite, just a sanity check that files parse, models instantiate, SQL returns expected columns). Run with: `cd dashboard-api && python3 scripts/verify-dashboard.py`

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/api/v1/summary` | All dashboard metrics in one call |
| `GET` | `/api/v1/approvals/pending` | Strategic approvals needing YES/NO |
| `POST` | `/api/v1/approvals/{id}/approve` | Approve + broadcast WS |
| `POST` | `/api/v1/approvals/{id}/deny` | Deny + broadcast WS |
| `GET` | `/api/v1/ceo-decisions` | Meghan's decisions (paginated, date filter) |
| `GET` | `/api/v1/leads/enrichment/daily` | 30-day bar chart data (goal %) |
| `GET` | `/api/v1/leads/enriched/recent` | Recently enriched leads |
| `GET` | `/api/v1/intel/searxng/leads` | SearXNG-discovered leads |
| `GET` | `/api/v1/intel/searxng/documents` | Combined KB + AnythingLLM intel |
| `GET` | `/api/v1/intel/triage/pending` | Items awaiting DIG DEEPER / IGNORE |
| `POST` | `/api/v1/intel/triage/{id}/dig-deeper` | Mark for investigation |
| `POST` | `/api/v1/intel/triage/{id}/ignore` | Dismiss |
| `GET` | `/api/v1/calendar` | Upcoming schedule from `calendar.effective_day` (`?days=`, `?system=crew2\|idemia`) |
| `GET` | `/api/v1/calendar/today` | Today's schedule across all systems |
| `GET` | `/api/v1/calendar/ics` | RFC 5545 iCal feed — subscribe from Google Calendar / Outlook |
| `WS` | `/api/v1/ws` | Real-time push (approvals, triage, enrichment) |

## Android Client

**Location:** `/home/successbrian/dashboard-android/`

**Screens:**
- Home: Stats row + goal bar + approval cards (giant YES/NO) + CEO decisions + enrichment chart + SearXNG feeds + triage cards
- Stack: Kotlin + Jetpack Compose + Hilt + Retrofit + kotlinx.serialization + OkHttp WebSocket

**BASE_URL:** `https://bone-how-delays-mountains.trycloudflare.com/` (Cloudflare tunnel)  
**Production:** `https://altair-dashboard-api.railway.app/` (after Railway deploy)

## Quick Start (Dev)

```bash
# API server
cd /home/successbrian/dashboard-api
./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8089

# Cloudflare tunnel (if needed)
./cloudflared tunnel --url http://localhost:8089
# → https://bone-how-delays-mountains.trycloudflare.com

# Test
curl https://bone-how-delays-mountains.trycloudflare.com/api/v1/summary
```

## Production Deploy (Railway + Neon)

```bash
# 1. Create Neon databases (3 projects): people_unified, ecosystem_central, anythingllm
# 2. Dump & restore from K11-Alpha
pg_dump -h 127.0.0.1 -U memory_writer people_unified > pu.sql
psql "postgresql://user:pass@ep-xxx.neon.tech/people_unified?sslmode=require" < pu.sql
# repeat for ecosystem_central, anythingllm

# 3. Railway
cd /home/successbrian/dashboard-api
railway login && railway init --name altair-dashboard
railway add postgresql
railway variables set PEOPLE_UNIFIED_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ECOSYSTEM_CENTRAL_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ANYTHINGLLM_DSN="${{Postgres.DATABASE_URL}}"
railway up
# → https://altair-dashboard-api.railway.app (stable, permanent)

# 4. Update Android ApiClient.kt BASE_URL to Railway URL
```

## Debug Script

```bash
bash /home/successbrian/debug-dashboard.sh
```

Checks: tunnel, local API, all endpoints, DB connections, uvicorn process, disk/memory, recent errors.

## Key Pitfalls

1. **JSONB from asyncpg returns strings** — `metrics` column in `agent_dreams` comes back as JSON string, not dict. Must `json.loads()` before Pydantic validation.

2. **AnythingLLM column names are camelCase** — `workspaceId`, `createdAt`, `docId`, `filename`, `metadata`. Use quoted identifiers: `wd."createdAt"`.

3. **People.people table is 205M rows** — don't query `enriched_at` directly. Use `people.tasks` (enrichment task types) with `completed_at` index for daily counts.

4. **SearXNG intel is split** — knowledge_bridge (sender-based) + AnythingLLM (workspace-based). Must combine and sort by `created_at`.

5. **Tunnel is ephemeral** — Cloudflare quick tunnels have no uptime guarantee. Use Railway for production.

6. **Startup race swallows first inbound** — gateway's initial `getUpdates` consumes queued messages before handler wires up. Ask Brian to re-send after cold start.

7. **User wants REAL data, not mockups** — Frustrated with mockups. All dashboard data must come from live API endpoints. No hardcoded/mock data in the app.

8. **Offline indicator must be a sticky top bar that pushes content down** — Not a floating overlay that blocks content. Use `fixed top-0 left-0 right-0` with `body.style.paddingTop = barHeight + 'px'` when shown.

9. **Debug panel for testing offline bar is essential** — User is on Windows 11 Chrome, needs easy way to force-show/hide offline bar and simulate offline/online states. Add debug panel in Settings with buttons: SHOW bar, HIDE bar, Simulate OFFLINE, Simulate ONLINE. Show bar height and online status in panel.

10. **Debug panel buttons need event listeners, not inline onclick** — Inline onclick handlers in the HTML didn't work. Use `document.getElementById('btn-id')?.addEventListener('click', ...)` in the script section after DOM loads.

11. **PWA must handle safe-area-inset-top for notches/Dynamic Island** — Use `env(safe-area-inset-top)` in CSS for `padding-top` on screens and `main` element. Add `body::before` pseudo-element for status bar background.

12. **Real data API integration** — All endpoints now return live data: CEO decisions with full metrics (scrapers killed, disk %, fresno counts, NPI found, etc.), 30-day enrichment chart from `people.tasks`, SearXNG leads from `search_discoveries`, intel from `knowledge_bridge` + AnythingLLM, approvals from `approval_requests`.

13. **PWA complexity causes browser cache issues** — Service worker caches stale app.js, user sees old version. Solution: cache-bust with `?v=TIMESTAMP` on all assets, or use simple single-file HTML (no SW, no manifest) that deploys instantly to here.now and forces fresh fetch.

14. **Simple single-file dashboard works better for rapid iteration** — When PWA cache/CSP issues block data loading, deploy a single HTML file with inline JS/CSS to here.now. No build, no SW, no manifest. Auto-refresh + pull-to-refresh + red error banner (tap to reload). See `references/simple-single-file-dashboard.md`.

15. **MSV enrichment chart pattern** — New endpoint `/api/v1/leads/enrichment/msv-daily` returns 7-day MSV-specific bar chart data. SQL filters `task_type = 'msv_enrich'`. Frontend renders blue bars with numeric values. See `references/msv-enrichment-chart.md`.

16. **here.now deployment** — Use `~/.agents/skills/here-now/scripts/publish.sh` with cache-busting `?v=TIMESTAMP`. Agent sign-in flow: request code → verify → save API key to `~/.herenow/credentials`. Permanent sites with authenticated mode. See `references/herenow-deployment.md`.

17. **CORS via Cloudflare Tunnel** — Tunnel automatically adds CORS headers when Origin header present. Frontend can call API directly from different origin (here.now → trycloudflare.com).

18. **Calendar endpoints need the 4th `altair` DB pool** — `db.py` gained an optional `_altair_pool` from `ALTAIR_DSN`. `memory_writer` must have `CONNECT` on the `altair` DB + `USAGE`/`SELECT` on `calendar.*` (granted Aug 2026). The ICS generator is `calendar_ics.py` (pure `build_ics(blocks, overrides, events)`). See the `calendar-scheduling` skill's `references/ics-feed.md` for the full recipe.

19. **`.env` may lack a trailing newline** — appending with `echo "X=..." >> .env` glues the new line onto the last existing line (e.g. `SEARXNG_URL=...ALTAIR_DSN=...`). Verify with a newline-aware splice, or `grep -c '^KEY=' .env` after append.

20. **uvicorn does NOT hot-reload** — after editing `main.py`/`db.py`/`calendar_ics.py`, restart the running process (`python3 -m uvicorn main:app --host 0.0.0.0 --port 8089` from `/home/successbrian/dashboard-api`). Port 8089 is prod; 8090 is taken by `tracking_service.py` — don't assume 8090 is free when picking a test port.

## References

- `references/debug-dashboard.sh` — full diagnostic script
- `references/deploy-railway.md` — step-by-step Railway + Neon deployment
- `references/endpoints.md` — complete endpoint reference with request/response examples
- `references/pitfalls.md` — detailed pitfall explanations and workarounds
- `references/here-now-integration.md` — here.now static hosting, Drives, Site Data, access control for dashboard frontend
- `references/mockups-mobile.md` — mobile dashboard mockups published to here.now