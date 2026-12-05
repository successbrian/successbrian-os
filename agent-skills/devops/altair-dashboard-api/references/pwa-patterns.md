# PWA Development Patterns for Altair Dashboard

## Overview
Complete Progressive Web App pattern for the Altair ecosystem dashboard. Published to here.now, installable on Android, with offline-first caching, WebSocket real-time updates, push notifications, and background sync.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Altair PWA (here.now)                     │
├─────────────────────────────────────────────────────────────┤
│  index.html          - 5 screens, bottom nav, safe-area     │
│  app.js              - AltairApp class, API, WS, SW, IDB    │
│  sw.js               - Service Worker (cache, sync, push)   │
│  manifest.json       - PWA metadata, icons, shortcuts       │
│  icons/              - 8 sizes (72-512px), maskable         │
└─────────────────────────────────────────────────────────────┘
                              │
                    WebSocket / REST
                              ▼
┌─────────────────────────────────────────────────────────────┐
│              Altair Dashboard API (FastAPI)                  │
│  /api/v1/summary, /approvals, /leads, /intel, /triage, WS   │
└─────────────────────────────────────────────────────────────┘
```

## Key Files

| File | Purpose |
|------|---------|
| `/tmp/altair-deploy/index.html` | 5 screens, bottom nav, safe-area CSS |
| `/tmp/altair-deploy/app.js` | AltairApp class: API, WS, SW, IDB, auto-refresh |
| `/tmp/altair-deploy/sw.js` | Service Worker: cache-first, network-first, push, background sync |
| `/tmp/altair-deploy/manifest.json` | PWA metadata, icons, shortcuts, display: standalone |
| `/tmp/altair-deploy/icons/` | 8 PNG sizes (72-512px), maskable |

## Screens (5)

| Screen | Features |
|--------|----------|
| **Home** | 4 stat cards (enriched, SearXNG, CEO, triage), goal bar, quick actions (Approve/Deny/Dig Deeper/Ignore), 30-day enrichment chart, CEO decisions |
| **Approvals** | Empty state → strategic approval cards with risk badges, giant APPROVE/DENY buttons |
| **Leads** | Filter tabs (Enriched/SearXNG/Pending/New), sortable table (name, source, email, score) |
| **Intel** | Triage cards with Dig Deeper/Ignore buttons, priority badges (Critical/Important/Resolved) |
| **Settings** | API status (all green), here.now account, display toggles (auto-refresh, push, dark mode), sign out |

## Navigation

Fixed bottom tab bar (Home/Approvals/Leads/Intel/Settings) — native app feel.
Query param deep linking: `/?screen=approvals`

## Safe Area / Notch Handling

```css
/* Viewport meta */
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">

/* Status bar background */
@supports (padding-top: env(safe-area-inset-top)) {
  body::before {
    content: '';
    position: fixed; top: 0; left: 0; right: 0;
    height: env(safe-area-inset-top);
    background: #020617; z-index: 100;
  }
}

/* Content padding */
@media (max-width: 640px) {
  .screen { padding-top: calc(env(safe-area-inset-top, 0.25rem) + 1rem); }
  main { padding-top: env(safe-area-inset-top, 0.25rem); }
}
```

**Key points:**
- `viewport-fit=cover` lets content extend under status bar
- `env(safe-area-inset-top)` = device notch/Dynamic Island height (0 on devices without)
- `body::before` pseudo-element fills status bar area with app background
- `main` padding-top pushes content below status bar
- Extra `+ 1rem` on `.screen` adds breathing room below status bar

## Service Worker Strategy

```javascript
// Cache-first for static assets (HTML, CSS, JS, fonts)
// Network-first for API calls (with offline cache fallback)
// Background sync for offline approvals/triage
// Push notifications via Web Push API
```

**Caching:**
- Static assets → cache-first (immutable after deploy)
- API GET → network-first, cache successful responses
- API POST → network-only, queue in IndexedDB on failure

**Background Sync:**
- Offline approvals → stored in `pendingApprovals` IndexedDB store
- Offline triage → stored in `pendingTriage` IndexedDB store
- On reconnect: `sync` event fires → flush queues

## WebSocket Real-Time

```javascript
const ws = new WebSocket('wss://bone-how-delays-mountains.trycloudflare.com/api/v1/ws');

ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  switch (msg.type) {
    case 'approval_new': addApproval(msg.payload); break;
    case 'approval_decided': updateApproval(msg.payload); break;
    case 'triage_decided': updateTriage(msg.payload); break;
    case 'enrichment_update': updateEnrichmentStats(msg.payload); break;
  }
};

// Auto-reconnect with exponential backoff (max 10 attempts, 30s cap)
```

## Push Notifications

```javascript
// Server sends push via Web Push API (VAPID)
// Service worker shows notification with actions
self.addEventListener('push', (event) => {
  const data = event.data.json();
  self.registration.showNotification(data.title, {
    body: data.body,
    icon: '/icons/icon-192.png',
    badge: '/icons/badge-72.png',
    actions: data.actions,
    tag: data.tag,
    requireInteraction: true
  });
});

// Click handler focuses existing window or opens new
self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  clients.matchAll().then(clients => {
    for (const client of clients) {
      if (client.url.includes(location.origin)) {
        client.postMessage({ type: 'NAVIGATE', screen: data.screen });
        return client.focus();
      }
    }
    clients.openWindow(data.url);
  });
});
```

## IndexedDB Schema

```javascript
// Database: AltairDashboard v1
// Stores: pendingApprovals, pendingTriage
// KeyPath: 'id'

// pendingApprovals: { id, decision, decided_by, decision_note, timestamp }
// pendingTriage: { id, decision, decided_by, note, timestamp }
```

## here.now Publishing

```bash
# Install skill
npx skills add heredotnow/skill --skill here-now -g -y

# Authenticate (one-time)
curl -sS https://here.now/api/auth/agent/request-code -H "content-type: application/json" -d '{"email":"aiprofits.2025@gmail.com"}'
# → enter code from email
curl -sS https://here.now/api/auth/agent/verify-code -H "content-type: application/json" -d '{"email":"aiprofits.2025@gmail.com","code":"8UBV-XV8Y"}'
# → save apiKey to ~/.herenow/credentials (chmod 600)

# Publish
~/.agents/skills/here-now/scripts/publish.sh /path/to/folder
# → returns https://{slug}.here.now/ (permanent, authenticated)

# Update existing
~/.agents/skills/here-now/scripts/publish.sh /path --slug {slug}

# Publish to workspace
~/.agents/skills/here-now/scripts/publish.sh /path --workspace altair-team
```

## Debug Checklist

Run `bash /home/successbrian/debug-dashboard.sh` for full diagnostic:

- Tunnel status (cloudflared PID)
- Local API (port 8089 health)
- Cloudflare tunnel (all 8 endpoints)
- All 3 DB connections (people_unified, ecosystem_central, anythingllm)
- Uvicorn process (PID, CPU, memory)
- Disk/memory
- Recent errors

## Known Pitfalls

1. **JSONB from asyncpg = strings** — `metrics` in `agent_dreams` comes back as JSON string. Must `json.loads()` before Pydantic.

2. **AnythingLLM camelCase columns** — `workspaceId`, `createdAt`, `docId`. Use quoted: `wd."createdAt"`.

3. **people.people = 205M rows** — never query `enriched_at` directly. Use `people.tasks` (enrichment task types) with `completed_at` index.

4. **SearXNG intel split** — knowledge_bridge (sender) + AnythingLLM (workspace). Combine and sort by `created_at`.

5. **Tunnel ephemeral** — Cloudflare quick tunnels restart. Use Railway for production.

6. **Startup race** — gateway's initial `getUpdates` consumes queued messages before handler wires up. Ask Brian to re-send after cold start.

7. **Offline indicator yellow bar** — was rendering at `top-4` (behind status bar). Fix: `top-20` + extra screen padding.

## Production Deploy

```bash
# Railway + Neon (recommended)
railway login && railway init --name altair-dashboard
railway add postgresql
railway variables set PEOPLE_UNIFIED_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ECOSYSTEM_CENTRAL_DSN="${{Postgres.DATABASE_URL}}"
railway variables set ANYTHINGLLM_DSN="${{Postgres.DATABASE_URL}}"
railway up
# → https://altair-dashboard-api.railway.app (stable, permanent)

# Update Android BASE_URL in ApiClient.kt
```