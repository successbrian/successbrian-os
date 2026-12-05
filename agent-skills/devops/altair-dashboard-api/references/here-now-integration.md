# here.now Integration for Strategic Dashboard

## Overview

here.now provides static hosting + Drives + Site Data + access control for the dashboard frontend. The FastAPI backend remains on Railway/Render with PostgreSQL; the Android app and web dashboard are published to here.now.

## Setup (Completed Aug 21, 2026)

```bash
# Install skill
npx skills add heredotnow/skill --skill here-now -g -y

# Authenticate
curl -sS https://here.now/api/auth/agent/request-code \
  -H "content-type: application/json" \
  -d '{"email": "aiprofits.2025@gmail.com"}'
# Check email for code, then:
curl -sS https://here.now/api/auth/agent/verify-code \
  -H "content-type: application/json" \
  -d '{"email":"aiprofits.2025@gmail.com","code":"CODE"}'
# Save API key
mkdir -p ~/.herenow && echo "API_KEY" > ~/.herenow/credentials && chmod 600 ~/.herenow/credentials
```

## Publishing Dashboard to here.now

```bash
# Build static dashboard (HTML/CSS/JS)
mkdir -p /tmp/dashboard && cp -r /path/to/dashboard/* /tmp/dashboard/
~/.agents/skills/here-now/scripts/publish.sh /tmp/dashboard
# → https://slug.here.now/ (permanent, authenticated)

# Update existing
~/.agents/skills/here-now/scripts/publish.sh /tmp/dashboard --slug existing-slug

# Publish to team workspace
~/.agents/skills/here-now/scripts/publish.sh /tmp/dashboard --workspace altair-team
```

## here.now Features for Dashboard

| Feature | Dashboard Use Case |
|---------|-------------------|
| **Static hosting** | HTML/CSS/JS dashboard, Android app PWA |
| **Drives** | Private file storage for dashboard assets, exports |
| **Site Data** | Lightweight KV for dashboard preferences, filters |
| **Access control** | Password-protected or invite-only dashboard |
| **Workspaces** | Team dashboard at `dashboard.altair.here.now` |
| **Custom domains** | `dashboard.brian.local` via CNAME |
| **SPA routing** | `--spa` flag for React/Vue/Compose web dashboards |
| **Proxy routes** | Forward `/api/*` to Railway backend |
| **Analytics** | Dashboard usage tracking |
| **Version history** | Rollback bad deploys |

## Mockups Published

- **Mobile mockups:** https://flint-vision-xcnf.here.now/
- **API docs:** https://zephyr-epoch-5k5v.here.now/

## Architecture

```
┌─────────────────┐     HTTPS/WSS      ┌──────────────────┐
│  here.now       │ ◄────────────────► │  Railway API     │
│  (static +      │  API calls +       │  (FastAPI +      │
│   SPA + WS)     │  WebSocket         │  PostgreSQL)     │
└─────────────────┘                    └──────────────────┘
```

## Key Files

- `~/dashboard-android/` — Android source
- `~/dashboard-api/` — FastAPI backend
- `/tmp/dashboard-mockups/mobile.html` — Mobile mockups source
- `~/.herenow/credentials` — API key (chmod 600)

## Limits & Quotas

- Free tier: generous for static sites
- Drives: 10GB default, expandable
- Site Data: 1000 records per site
- Custom domains: unlimited on paid, 1 on free