# Altair ↔ Lyra ↔ SBOS Deep Integration

Status: Designed Sep 20 2026. Node Echo is NOT built — design targets current stack only.

## Current Architecture (verified Sep 20 2026)

| Layer | Component | Status |
|-------|-----------|--------|
| A2A Hub | Node Zero (100.118.196.66:18087), 15 agents registered | ✅ Active |
| Altair A2A Bridge | `altair_a2a_bridge.py`, registers as `altair@k11-alpha` | ✅ systemd service |
| Lyra Pipeline Monitor | 30-min cycles, 4-layer progressive response | ✅ systemd service |
| Lyra 15min Health | Separate service, structured health checks | ✅ systemd service |
| SBOS Services | `successbrian-os-aggregator`, `successbrian-os-ingester`, `successbrian-svc`, `a2a-agent-bridge` | ✅ All active |
| Second Brain | `public.second_brain`, 1000+ entries, mostly access_count=0 | ⚠️ Write-only |

## Key Components

### A2A Hub (`a2a_hub.py`)
- JSON-RPC 2.0 HTTP server on port 18087
- Methods: `agents/register`, `agents/heartbeat`, `agents/list`, `message/send`, `message/poll`, `message/ack`
- Heartbeat TTL: 300s
- Current registered agents (15): altair, dealsdesk, mavity-zero, meghan-alpha, oliabo-drjerry-zoom, oliabo-edina, oliabo-followup, oliabo-lead, oliabo-mentor, real-estate-intel, real-estate-lead, trafficstreemz, vera, watchdog-node-zero, lyra

### Altair A2A Bridge (`altair_a2a_bridge.py`)
- Polls A2A hub for messages every 10s
- Sends heartbeat every 30s
- Checks `altair.knowledge_bridge` every 60s for unread messages
- Writes to `~/.hermes/profiles/altair/inbox/` and `~/A2A-INBOX.md`
- Sets `~/.a2a-alert` file for main session notification

### Lyra Router (`lyra_router.py`)
- Classifies issues via regex patterns into categories (pipeline_stall, service_down, gateway_dead, etc.)
- Routes to specific agents via `public.lyra_issue_routing` table
- NEVER broadcasts to 'all' — Brian's mandate: only concerned agents see reports
- Silent when healthy

### Lyra SBOS Module (`lyra_sbos.py`)
- Registers Lyra in `successbrian_os.agents`
- Writes structured logs via `successbrian_os.write_log()`
- Consumes tasks from `successbrian_os.tasks`
- Maintains heartbeat/last_seen

### Goal Metrics (`goal_metrics.py`)
- Measures output against goals
- Integrates with `public.pipeline_counters`, `public.system_kpis`, `public.quality_metrics`
- Feeds issues when KPIs drop below threshold

## Integration Design (proposed Sep 20 2026)

### 1. A2A Hub ↔ Task Queue Integration
- Add `agent_id` column to `public.action_items`
- Extend `altair_intake.py` to accept `--agent <a2a_agent_id>`
- On task creation: query A2A hub `/agents/list` for agent health
- On heartbeat loss: auto-reassign tasks

### 2. Lyra Router → Second Brain Auto-Tagging
- Modify `lyra_router.route_issue()` to write to `second_brain`
- Topic = `lyra-issue-{category}`, tags = `[category, "lyra", "auto-generated"]`
- Adds `recheck_registry` entries for each category (interval_days=7)

### 3. Unified Health State Machine
- Create `ecosystem_central.system_health_state` table
- Each health checker writes verdict (upsert on `component`)
- Single consumer (Lyra pipeline monitor even cycles) reads and:
  - Alerts ONLY on status transitions
  - Auto-resolves on recovery
  - Routes via `lyra_router`

### 4. Second Brain → Task Generator Cron
- Daily cron (06:00) queries `second_brain` for `tags && ARRAY['critical','urgent','blocked']`
- Auto-creates `action_item` via `altair_intake.py`
- Increments `access_count` to prevent re-firing

## Node Echo Status

NOT BUILT as of Sep 20 2026. A2A hub remains on Node Zero (100.118.196.66).
Any integration design must target Node Zero as the sole operational A2A hub.
Node Echo is a future target only.

## Files

- `/home/successbrian/scripts/altair_a2a_bridge.py` — Altair's A2A bridge
- `/home/successbrian/scripts/a2a_hub.py` — A2A hub server
- `/home/unified_people_pipeline/pipeline/lyra_pipeline_monitor.py` — Lyra main loop
- `/home/unified_people_pipeline/pipeline/lyra_router.py` — Issue classifier/router
- `/home/unified_people_pipeline/pipeline/lyra_sbos.py` — Lyra SBOS integration
- `/home/unified_people_pipeline/pipeline/goal_metrics.py` — Goal metrics engine
- `/home/successbrian/scripts/a2a_agent_sender.py` — CLI message sender
- `/home/successbrian/scripts/a2a_multi_channel_bus.py` — Multi-channel bus