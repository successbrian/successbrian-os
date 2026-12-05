---
name: fastapi-realtime-dashboard-pwa
description: "FastAPI real-time dashboard with PWA for monitoring."
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# FastAPI Real-Time Dashboard with PWA Frontend

Complete pattern for building ecosystem dashboards with:
- FastAPI async backend with multi-database connections (PostgreSQL)
- Real-time WebSocket for live updates (approvals, intel, enrichment)
- PWA frontend (installable on Android, offline-first, service worker)
- Debug panel for testing offline/online states

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  FastAPI Backend (port 8089)                                │
│  ├── /api/v1/summary          → Dashboard overview          │
│  ├── /api/v1/approvals/*      → Strategic approvals         │
│  ├── /api/v1/ceo-decisions    → Meghan heartbeat decisions  │
│  ├── /api/v1/leads/enrichment/* → Enrichment charts         │
│  ├── /api/v1/intel/searxng/*  → Intel feed + triage         │
│  ├── /api/v1/ws               → WebSocket real-time         │
│  └── /sw.js, /manifest.json   → PWA assets                  │
└─────────────────────────────────────────────────────────────┘
                              │
                    Cloudflare Tunnel / here.now
                              │
                    ┌─────────▼─────────┐
                    │  PWA Frontend     │
                    │  • 5 screens      │
                    │  • Offline-first  │
                    │  • WebSocket live │
                    │  • Installable    │
                    └───────────────────┘
```

## Database Connections

Three PostgreSQL databases via asyncpg pools:

| Database | Purpose | Connection |
|----------|---------|------------|
| `people_unified` | Leads, tasks, enrichment, searches | `PEOPLE_UNIFIED_DSN` |
| `ecosystem_central` | Approvals, CEO decisions, intel triage | `ECOSYSTEM_CENTRAL_DSN` |
| `anythingllm` | SearXNG intel documents | `ANYTHINGLLM_DSN` |

Pool config: `min_size=2, max_size=10, command_timeout=30`

## Key Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | Health check |
| `GET /api/v1/summary` | Dashboard overview (approvals, CEO, enrichment, intel) |
| `GET /api/v1/approvals/pending` | Strategic approvals |
| `POST /api/v1/approvals/{id}/approve\|deny` | Approve/deny actions |
| `GET /api/v1/ceo-decisions` | Meghan's CEO decisions |
| `GET /api/v1/leads/enrichment/daily` | 30-day enrichment chart |
| `GET /api/v1/leads/enrichment/msv-daily` | **7-day MSV enrichment bar chart** |
| `GET /api/v1/intel/searxng/documents` | Intel feed (Lyra/Meghan/DealDesk) |
| `GET /api/v1/intel/searxng/leads` | SearXNG discovered leads |
| `GET /api/v1/intel/triage/pending` | Intel triage queue |
| `POST /api/v1/intel/triage/{id}/dig-deeper\|ignore` | Triage actions |
| `WS /api/v1/ws` | Real-time WebSocket |

## PWA Frontend

### Features
- **5 screens**: Home, Approvals, Leads, Intel, Settings
- **Fixed bottom nav** with 5 tabs
- **Offline-first** with service worker caching
- **Sticky offline indicator** - slides down from top, pushes content down (doesn't float over)
- **WebSocket** real-time updates (approvals, intel, enrichment)
- **Background sync** for offline approvals/triage
- **IndexedDB** for offline data persistence
- **Push notifications** ready (VAPID)
- **Pull-to-refresh** on all screens
- **Auto-refresh** every 30s when visible
- **Safe-area handling** for notches/Dynamic Island
- **Installable** on Android (PWA)
- **Connection status indicators**: green line on success, red banner on failure (tap to retry)
- **Cache-busting** via query parameter (`?v=TIMESTAMP`) on app.js
- **Debug panel** in Settings for testing offline/online states

### Simple Single-File Alternative — HTMX + Bilingual String Return
When PWA complexity causes issues (cache, CSP, service worker), use a single FastAPI endpoint that returns complete HTML as a Python f-string. No Jinja2, no templates directory, no build step.

```python
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

app = FastAPI()

def html_page(title, **kwargs) -> str:
    return f'''<!DOCTYPE html>
<html><head><title>{title}</title>
<script src="https://unpkg.com/htmx.org@1.9.10"></script>
<style>/* dark theme, badges, tables */</style>
</head><body>{kwargs.get('body','')}</body></html>'''

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    data = fetch_data()  # psycopg2 rows → dicts with ISO-serialized datetimes
    html = f'''...full page with f-string {...}...'''
    return HTMLResponse(html)

@app.post("/toggle")
async def toggle(key: str = Form(...), value: str = Form(...)):
    update_db(key, value)  # flip the switch in PostgreSQL
    # Return ONLY the changed badge element — HTMX swaps it in-place
    return HTMLResponse(f'<span class="badge {"on" if value == "true" else "off"}">{"ON" if value == "true" else "OFF"}</span>')
```

**Why this beats PWA for control panels:**
- One `.py` file, one port, no build step
- HTMX handles all interactivity (badge toggles, table refresh)
- Dark theme + badges + tables in ~200 lines of inline CSS
- Deploy: `python3 sbos_dashboard.py` — done
- Dashboard live: `http://localhost:8092` (SBOS Outreach Control Center, Sep 1 2026)

**Key lessons from Sep 1 2026:**
- Avoid `TemplateResponse("dashboard.html", {"request": request, ...})` unless you have a templates dir — it requires Jinja2 setup and fails at runtime if the dir is missing
- Build HTML as f-strings in Python, return `HTMLResponse(...)` directly — more robust for one-off dashboards
- `datetime` objects from psycopg2 are NOT JSON-serializable — always `.isoformat()` before embedding in JSON/HTML
- Always use `/usr/bin/python3` not the venv wrapper in crontab (SIGTERM propagation kills children)
- Write a quick `curl` + Python verification script before calling it done — test the toggle, the API, and the DB state

**Pitfall — avoid backslash-in-f-string:** Python f-strings can't contain literal backslashes inside `{}` expressions. If you need `\n` or regex flags, assign to a variable first:
```python
blocked_class = "blocked"  # not f'class="blocked"' inside a dict that's then used in another f-string
html += f'<tr class="{blocked_class}">'
```

### Offline Indicator Pattern

### Offline Indicator Pattern

```javascript
// Sticky top bar that pushes content down (not floating over)
<div id="offline-indicator" class="fixed top-0 left-0 right-0 z-40 -translate-y-full transition-transform duration-300 bg-amber-500/90 text-black px-4 py-2 border-b border-amber-500/30">
  <svg class="w-5 h-5 flex-shrink-0">...</svg>
  <span class="text-sm font-medium">You're offline - showing cached data</span>
</div>

// CSS: body gets paddingTop = bar height when offline
document.body.style.paddingTop = barHeight + 'px';
```

### Debug Panel (Settings → 🧪 Open Debug Panel)

```javascript
// Exposed functions for console testing
forceOfflineBar(true)   // Show bar, push content down
forceOfflineBar(false)  // Hide bar, restore layout
simulateOffline()       // Override navigator.onLine = false
simulateOnline()        // Restore navigator.onLine = true
updateDebugInfo()       // Refresh debug panel
```

## Service Worker

- **Cache-first** for static assets (HTML, CSS, JS, fonts)
- **Network-first** for API calls with offline fallback
- **Background sync** for offline approvals/triage
- **Push notifications** for approvals/intel alerts
- **Auto-update** notification when new SW installed

## Deployment

### Local Development
```bash
cd dashboard-api
./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8089
```

### Cloudflare Tunnel (for external access)
```bash
cloudflared tunnel --url http://localhost:8089
# → https://xxx.trycloudflare.com
```

### here.now PWA Hosting
```bash
~/.agents/skills/here-now/scripts/publish.sh /path/to/pwa --slug my-dashboard
# → https://my-dashboard.here.now (permanent, HTTPS)
```

### Railway (permanent HTTPS)
```bash
railway login
railway init --name altair-dashboard
railway add postgresql
railway variables set PEOPLE_UNIFIED_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ECOSYSTEM_CENTRAL_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ANYTHINGLLM_DSN="${{Postgres.DATABASE_URL}}"
railway up
# → https://altair-dashboard-api.railway.app
```

## Pitfalls & Fixes

| Issue | Fix |
|-------|-----|
| Offline bar floats over content | Use `fixed top-0 left-0 right-0` + `body.style.paddingTop = barHeight` |
| Debug panel buttons don't work | Use `addEventListener` not inline `onclick` (CSP) |
| Offline bar hidden in status bar | Add `env(safe-area-inset-top)` padding + `body::before` background |
| WebSocket disconnects | Exponential backoff reconnect (max 10 attempts, 30s cap) |
| PWA icons not loading | Generate all 8 sizes (72-512px), include in manifest |
| API CORS errors | Set `CORS_ORIGINS=*` in .env |
| Database connection timeout | Increase `command_timeout=30` in pool config |

## Support Files

```
references/
├── architecture.md          # This file
├── api-endpoints.md         # Complete endpoint reference
├── database-schema.md       # Key tables and queries
├── pwa-manifest.md          # Manifest and icon requirements
├── websocket-protocol.md    # Message types and handling
├── offline-pattern.md       # Offline indicator + debug panel
└── deployment.md            # Tunnel, Railway, here.now steps

scripts/
├── verify-dashboard.sh      # Health check all endpoints
├── deploy-pwa.sh            # Publish to here.now
└── start-api.sh             # Start API with venv
```

## Verification Checklist

Run after deployment:
```bash
# All endpoints return 200 with real data
curl -sf https://your-url/health
curl -sf https://your-url/api/v1/summary
curl -sf https://your-url/api/v1/leads/enrichment/msv-daily
curl -sf https://your-url/api/v1/ceo-decisions
curl -sf https://your-url/api/v1/intel/searxng/documents
curl -sf https://your-url/api/v1/intel/searxng/leads
curl -sf https://your-url/api/v1/approvals/pending
```

All endpoints must return real database data (not mock/mockup).