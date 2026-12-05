---
name: dashboard-api
description: Build real-time dashboard APIs with PWA frontends.
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Dashboard API Skill

Build and deploy real-time dashboard APIs with PWA frontends for ecosystem monitoring. Covers FastAPI backend with PostgreSQL, WebSocket real-time updates, PWA frontend with Service Worker, cache-busting, and deployment to here.now.

## Architecture Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  PostgreSQL     │────▶│  FastAPI        │────▶│  PWA Frontend   │
│  (people_unified│     │  (port 8089)    │     │  (here.now)     │
│   ecosystem_    │     │  WebSocket      │     │  Service Worker │
│   central)      │     │  REST API       │     │  Cache-busting  │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

## Key Components

### 1. FastAPI Backend (`dashboard-api/main.py`)
- **Database connections**: AsyncPG pools for `people_unified`, `ecosystem_central`, `anythingllm`
- **REST endpoints**: `/api/v1/summary`, `/approvals`, `/ceo-decisions`, `/leads/enrichment/*`, `/intel/*`, `/triage`
- **WebSocket**: `/api/v1/ws` for real-time approval/intel updates
- **CORS**: Configured for `https://*.here.now` origins
- **Error handling**: Structured error responses with logging

### 2. PWA Frontend (`altair-deploy/`)
- **index.html**: 5-screen SPA (Home, Approvals, Leads, Intel, Settings)
- **app.js**: Vanilla JS with WebSocket, auto-refresh, pull-to-refresh
- **sw.js**: Service Worker with offline-first caching, background sync
- **manifest.json**: PWA manifest for Android installability
- **Cache-busting**: `?v=TIMESTAMP` on app.js, Service Worker caches versioned assets

### 3. Deployment Pipeline
- **Cloudflare Tunnel**: `cloudflared tunnel --url http://localhost:8089` → `https://*.trycloudflare.com`
- **here.now**: `~/.agents/skills/here-now/scripts/publish.sh deploy-dir --slug SLUG`
- **CORS**: Cloudflare adds `access-control-allow-origin` for here.now subdomain

## Critical Patterns Learned

### 1. Cache-Busting for PWA Updates
```html
<script src="/app.js?v=202608220930" async defer></script>
```
```javascript
// sw.js
const STATIC_ASSETS = ['/app.js?v=202608220930', ...];
```
Force fresh fetch on every deploy. Update timestamp on each publish.

**User Requirement:** Windows 11 Chrome requires `Ctrl+Shift+R` hard refresh. Always instruct user to hard refresh after deploy. Browser cache is aggressive on Windows.

### 1b. Simple HTML > Complex PWA
**User preference:** "make it fucking work" - user got frustrated with complex PWA. Simple single-file HTML with vanilla JS, no build steps, no Service Worker, direct API calls works better. Deploy to here.now as single `index.html`.

**Dashboard Goals:** MSV target is **10,000/day** (not 100). Actual 30-day production:
- Peak (Aug 2-8): 3,222/day avg, peak 5,340 (Aug 5)
- Crash (Aug 9-14): 240/day avg
- Dead (Aug 15-17): 0
- Recovery (Aug 18-22): 272/day avg

Pipeline is **critically stalled** - Lyra alerts show SearXNG worker ZERO throughput, MSV hit rate 0%, 1.8M enrichment tasks stuck. Dashboard must reflect real goal vs reality.

### 2. CORS for Cross-Origin API (here.now → Cloudflare Tunnel)
Cloudflare Tunnel adds CORS headers automatically when Origin header present:
```
access-control-allow-origin: https://your-slug.here.now
access-control-allow-credentials: true
access-control-allow-methods: DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT
```
Frontend uses direct tunnel URL: `https://bone-how-delays-mountains.trycloudflare.com/api/v1`

### 3. Service Worker Configuration
```javascript
const STATIC_ASSETS = [
  '/app.js?v=202608220930',  // Include versioned assets
  '/index.html',
  '/manifest.json',
  // External CDN assets
];
```
Cache versioned assets, not bare filenames.

### 4. WebSocket with Auto-Reconnect
```javascript
setupWebSocket() {
  this.ws = new WebSocket(wssUrl);
  this.ws.onclose = () => this.scheduleReconnect();
  // Exponential backoff: min(1000 * 2^attempts, 30000)
}
```

### 5. Error Handling Pattern
```javascript
async loadData() {
  try {
    const res = await fetch(`${this.apiBase}/endpoint`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    console.log('Data:', data);
    this.render(data);
  } catch (e) {
    console.error('Load failed:', e);
    this.showToast('Failed to load', 'error');
  }
}
```

### 6. Real-Time Charts with Real Data
```javascript
renderMsvEnrichmentChart(data) {
  const maxVal = Math.max(...data.map(d => d.msv_count), 1);
  container.innerHTML = data.map(d => `
    <div class="flex flex-col items-center flex-1">
      <div class="w-full bg-gradient-to-t from-blue-400 to-blue-600 rounded-t" 
           style="height: ${Math.max((d.msv_count / maxVal) * 100, 2)}%"></div>
      <span class="text-[10px] text-slate-500 mt-1">${d.date.split('-').slice(1).join('-')}</span>
      <span class="text-[10px] text-blue-400 font-mono font-bold mt-0.5">${d.msv_count}</span>
    </div>
  `).join('')};
}
```

### 7. Debug Panel for Testing
Add hidden debug panel accessible from Settings:
```javascript
// Expose functions to window for console testing
window.forceOfflineBar = forceOfflineBar;
window.simulateOffline = simulateOffline;
window.simulateOnline = simulateOnline;
```

### 8. Offline Indicator as Sticky Banner
```css
#offline-indicator {
  position: fixed; top: 0; left: 0; right: 0; z-index: 40;
  transform: translateY(-100%); transition: transform 300ms;
}
#offline-indicator.visible { transform: translateY(0); }
body.offline { padding-top: var(--bar-height); }
```

## API Endpoints Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/summary` | GET | Dashboard summary stats |
| `/api/v1/approvals/pending` | GET | Pending approvals |
| `/api/v1/approvals/{id}/approve` | POST | Approve |
| `/api/v1/approvals/{id}/deny` | POST | Deny |
| `/api/v1/ceo-decisions` | GET | Meghan's decisions |
| `/api/v1/leads/enrichment/daily` | GET | 30-day enrichment chart |
| `/api/v1/leads/enrichment/msv-daily` | GET | 7-day MSV chart |
| `/api/v1/intel/searxng/leads` | GET | SearXNG leads |
| `/api/v1/intel/searxng/documents` | GET | Intel feed |
| `/api/v1/intel/triage/pending` | GET | Triage queue |
| `/api/v1/intel/triage/{id}/dig-deeper` | POST | Mark for review |
| `/api/v1/intel/triage/{id}/ignore` | POST | Dismiss |
| `/api/v1/ws` | WS | Real-time updates |

## Deployment Commands

```bash
# 1. Start API server
cd dashboard-api && ./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8089

# 2. Start Cloudflare tunnel (separate terminal)
cloudflared tunnel --url http://localhost:8089

# 3. Deploy PWA to here.now
cd altair-deploy
~/.agents/skills/here-now/scripts/publish.sh deploy-dir --slug your-slug

# 4. Update cache-bust timestamp on changes
sed -i 's/v=.*/v='$(date +%Y%m%d%H%M)'/' index.html sw.js
```

## Common Pitfalls

| Issue | Solution |
|-------|----------|
| PWA shows stale data | Update `?v=TIMESTAMP` in index.html and sw.js, republish |
| CORS errors | Ensure Cloudflare tunnel receives Origin header; check Cloudflare dashboard |
| WebSocket fails | Check tunnel supports WebSocket; verify `wss://` URL |
| Offline bar blocks content | Use `body.style.paddingTop = barHeight` instead of fixed positioning |
| Buttons don't work | Use `element.addEventListener()` not inline `onclick` |
| Charts empty | Verify API returns data; check console for fetch errors |
| Service Worker caches old | Version all assets in `STATIC_ASSETS` array |

## Support Files

- `references/msv-production-history.md` — 30-day MSV enrichment production data, pipeline status, dashboard configuration
- `templates/dashboard-template.html` — Single-file dashboard template with configurable metrics, 7-day/30-day charts, CEO decisions, intel feed, leads. Use for rapid dashboard deployment.
- `scripts/verify-deploy.sh` — Verification script for deployment health

---

*Last updated: 2026-08-22 — Built from live deployment for Brian's ecosystem dashboard*