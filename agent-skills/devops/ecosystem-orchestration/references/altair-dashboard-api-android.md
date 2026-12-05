# Altair Dashboard API + Android App

**Created:** Aug 21, 2026  
**Purpose:** Native Android dashboard for Brian's ecosystem — strategic approvals, CEO decisions, lead enrichment, SearXNG intel, triage. Not Telegram.

## Architecture

| Component | Tech | Location |
|-----------|------|----------|
| API Server | FastAPI + asyncpg (port 8089) | `/home/successbrian/dashboard-api/` |
| Android App | Kotlin + Jetpack Compose + Hilt | `/home/successbrian/dashboard-android/` |
| WebSocket | OkHttp real-time push | `/api/v1/ws` |

## Data Sources (PostgreSQL-First)

| Dashboard Item | Source DB | Query Table |
|----------------|-----------|-------------|
| Strategic approvals | `ecosystem_central` | `altair.approval_requests` |
| Meghan CEO decisions | `ecosystem_central` | `altair.agent_dreams` (agent_name='meghan') |
| Lead enrichment daily | `people_unified` | `people.tasks` (completed/done enrich types) |
| Goal % bar | `people_unified` | Derived from tasks vs target=100/day |
| SearXNG leads | `people_unified` | `people.search_discoveries` (source ILIKE '%searxng%') |
| SearXNG intel | `ecosystem_central` + `anythingllm` | `altair.knowledge_bridge` + `workspace_documents` |
| Intel triage | `ecosystem_central` | `altair.intel_triage` (new table) |

**Critical:** User explicitly required `people_unified.people.people` for lead scraping/enrichment — NOT `ecosystem_central.lead_scraper.oliabo_leads`. The enrichment stats use `people.tasks` (task_type IN enrich/msv_enrich/vera_enrich/holehe_enrich/maigret_enrich, status IN completed/done) for performance on 205M-row people table.

## API Endpoints

```
GET  /api/v1/summary                           # Dashboard summary (all widgets)
GET  /api/v1/approvals/pending                 # Strategic approvals
POST /api/v1/approvals/{id}/approve            # YES button
POST /api/v1/approvals/{id}/deny               # NO button
GET  /api/v1/ceo-decisions                     # Meghan decisions (paginated)
GET  /api/v1/leads/enrichment/daily            # 30-day bar chart data
GET  /api/v1/leads/enriched/recent             # Recent enriched leads
GET  /api/v1/intel/searxng/leads               # SearXNG-discovered leads
GET  /api/v1/intel/searxng/documents           # SearXNG intel (KB + AnythingLLM)
GET  /api/v1/intel/triage/pending              # Dig deeper / ignore queue
POST /api/v1/intel/triage/{id}/dig-deeper      # Dig deeper action
POST /api/v1/intel/triage/{id}/ignore          # Ignore action
WS   /api/v1/ws                                # Real-time push
```

## Android App Screens

1. **Home** — Scrolling dashboard: stats row → goal % bar → approval cards (giant APPROVE/DENY) → CEO decisions → enrichment chart → SearXNG leads/intel → triage cards (DIG DEEPER/IGNORE)
2. Dark theme (00D4AA teal primary), Material3, Compose

## Running

```bash
# API (already running on K11)
cd /home/successbrian/dashboard-api
./venv/bin/uvicorn main:app --host 0.0.0.0 --port 8089

# Android
cd /home/successbrian/dashboard-android
./gradlew assembleDebug
adb install app/build/outputs/apk/debug/app-debug.apk
```

**Note:** API `BASE_URL` in `ApiClient.kt` = `http://100.118.196.66:8089/`. Update if phone not on Tailscale/VPN to K11.

## Integration with Ecosystem

- Cron can create approvals: `python -m approval_client request "Restart fleet" "High load" --risk high --action restart_gateways`
- WebSocket pushes: approval_new, approval_decided, triage_decided, enrichment_update, goal_update
- ntfy topic `altair-dashboard` for push notifications
- Fits Brian's rule: deterministic workflows (cron/n8n/Python) over agent autonomy