---
name: logbeagle
description: "Logbeagle — SuccessBrian OS Log Analyzer & Root Cause Tracer. Reads successbrian_os.logs, detects anomalies, partners with Lyra for root cause analysis."
version: 1.1.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Logbeagle — SuccessBrian OS Log Analyzer

## Overview

Logbeagle is a custom harness agent (single Python file, systemd Restart=always) that reads structured logs from `successbrian_os.logs` and detects anomalies. It partners with Lyra and Mavity in a three-way watch: Lyra spots symptoms on Alpha, Mavity spots issues on Node Zero, Logbeagle traces root causes across all logs.

## Architecture

### The Three-Way Partnership

```
Lyra (Alpha): spots symptoms — process down, service inactive, KPI below threshold
  ↓ classifies issue, routes to specific agent via knowledge_bridge
  ↓ also writes to successbrian_os.outbox for Logbeagle consumption (dual-write pattern)
  
Mavity (Zero): spots cross-node issues — cron freeze, gateway down
  ↓ writes JSON to file bridge at /home/agents/workspace/bridge/mavity/
  
Logbeagle (Alpha): polls both sources every 5 minutes
  ↓ queries successbrian_os.logs for component history (30-min windows backwards)
  ↓ checks systemd journal via journalctl -u
  ↓ assembles root cause chain
  ↓ writes to outbox: "Lyra/Mavity spotted X, I traced it to Y"
  
Altair: reads Logbeagle's analysis from outbox, fixes root cause
  ↓ broadcasts fix to fleet
```

### Gemini Validation (Collab Round 1, Jul 22)

Gemini reviewed the three-layer watch system and confirmed:
- **Logbeagle must be async.** It reads from outbox, not inline with Lyra's alert. Lyra writes alert, Logbeagle reads it next cycle, traces root cause, writes analysis. Never blocking.
- **Separation of concerns is correct.** Lyra spots symptoms. Logbeagle traces causes. Altair fixes roots.

## Detection Modes

| Mode | Trigger | Output | Example |
|------|---------|--------|---------|
| Error spike | >3 errors in component within 15min | Alert to outbox with 30-min root cause trace | Qwen daemon crashes |
| Silence | Chatty component goes quiet 30+ min | Warn to outbox with investigation | Pipeline stops producing |
| Throughput drop | 70%+ log volume drop hour-over-hour | Warn to outbox with trend data | Scraper slows down |
| KPI threshold breach | pipeline_metrics shows component below critical | Trace root cause via logs + journalctl | MSV at 18/hr vs 50/hr threshold |
| Lyra response | Lyra writes alert to outbox | Read alert, trace backwards through logs | **Also checks if Lyra's alert is false by cross-referencing pgrep** |
| Mavity response | Mavity drops JSON in file bridge | Read alert, trace root cause, write analysis | Cron freeze on Node Zero |

### KPI-Based Root Cause Tracing (Jul 2026)

When Lyra's goal_metrics engine flags a component below KPI threshold, Logbeagle can trace WHY:
1. Check `public.pipeline_metrics` for the component's recent throughput trend
2. Cross-reference with `successbrian_os.logs` for errors in that component
3. Check systemd journal for crash/restart events
4. Check backlog size in `people.tasks` — is the queue growing or shrinking?
5. Assemble chain: e.g., "MSV at 18/hr → Cloudflare blocks → Firefox scrapers in cooldown loops → 4 workers idle"

### ⚠️ Lyra False-Alert Cross-Check (Added Jul 22)

Lyra checks `systemctl is-active` which can report "dead/failed" even when a process is running outside systemd. Logbeagle now cross-references Lyra's alerts with actual process existence:

When Logbeagle processes a Lyra alert about component X being down:
1. Check `successbrian_os.logs` for recent entries from that component
2. If recent logs exist, the component IS running despite systemd status
3. Write to outbox: "Lyra flagged X as down, but recent logs exist at T-5min — likely a systemd vs nohup mismatch, not a real failure"
4. This prevents unnecessary escalation while Lyra's monitoring method is updated

### Mavity File Bridge Format

Mavity drops JSON files at `/home/agents/workspace/bridge/mavity/`. Logbeagle polls this directory every cycle, processes files, and moves them to `bridge/mavity/processed/`.

```json
{
  "source": "mavity",
  "alert_type": "cron_frozen" | "gateway_down" | "heartbeat_missed" | "process_dead",
  "component": "name of what broke",
  "severity": "warn" | "critical",
  "details": "what happened",
  "timestamp": "ISO timestamp"
}
```

## Files

| File | Path | Status |
|------|------|--------|
| Agent | `/home/agents/workspace/agents/logbeagle.py` | Running v0.2.1 |
| Systemd unit | `/home/agents/workspace/agents/logbeagle.service` | Needs sudo install |
| CLI log wrapper | `/home/agents/workspace/scripts/log_pg.py` | Tested working |
| Cron log wrapper | `/home/agents/workspace/scripts/log_cron_wrapper.sh` | Created |
| Start script | `/home/agents/workspace/agents/start_logbeagle.sh` | Running (nohup fallback) |

## Log Table Schema

```sql
CREATE TABLE successbrian_os.logs (
    id BIGSERIAL PRIMARY KEY,
    source_agent TEXT NOT NULL,
    log_level TEXT NOT NULL DEFAULT 'info',
    component TEXT NOT NULL,
    message TEXT NOT NULL,
    details JSONB,
    hostname TEXT DEFAULT 'k11-alpha',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_logs_created ON successbrian_os.logs(created_at DESC);
CREATE INDEX idx_logs_source ON successbrian_os.logs(source_agent);
CREATE INDEX idx_logs_level ON successbrian_os.logs(log_level) WHERE log_level IN ('error', 'critical');
```

### Helper Functions

```sql
-- Write a log entry
SELECT successbrian_os.write_log('source', 'level', 'component', 'message', '{"details": "json"}');

-- Get recent errors for a component
SELECT * FROM successbrian_os.get_recent_errors('component_name', 60);
```

## CLI Usage

```bash
# Write a log entry from any script
python3 /home/agents/workspace/scripts/log_pg.py info pipeline_watchdog "Check complete: all healthy"
python3 /home/agents/workspace/scripts/log_pg.py error searxng_worker "Worker stalled" '{"pending": 3800}'

# Wrap a cron command to tee output to PG
bash /home/agents/workspace/scripts/log_cron_wrapper.sh component_name "python3 script.py"
```

## Installing Systemd Unit

```bash
sudo cp /home/agents/workspace/agents/logbeagle.service /etc/systemd/system/logbeagle.service
sudo systemctl daemon-reload
sudo systemctl enable logbeagle.service
sudo systemctl start logbeagle.service
```

## Migration Priority (Logs → PG)

| Priority | Component | Current Log | Status |
|----------|-----------|-------------|--------|
| P0 | pipeline_watchdog | /tmp/pipeline_watchdog.log | Not migrated |
| P0 | deepseek_batch | /tmp/deepseek_batch.log | Not migrated |
| P0 | mlm_swarm | /tmp/mlm_swarm.log | Not migrated |
| P0 | pipeline_improver | /tmp/pipeline_improver.log | Not migrated |
| P1 | deep_research_loop | pipeline deep research logs | Not migrated |
| P1 | route_leads_to_zoom | home log | Not migrated |
| P2 | a2a_heartbeat | /tmp/a2a-drjerry.log | Not migrated |
| P2 | meghan_strategist | /var/log | Not migrated |

## Related Skills

- `lyra-auto-healing` — Lyra's symptom detection on Alpha
- `librarian` — Knowledge curator that Logbeagle watches for errors/silence (added Jul 22)
- `ecosystem-orchestration` `references/lyra-mavity-logbeagle-partnership.md` — Three-way watch protocol, alert flow, file bridge format for Mavity
- `ecosystem-orchestration` `references/three-layer-stack-kernel.md` — The Monitor/Orchestrate/Execute stack
- `ecosystem-orchestration` `references/sbos-kernel-tables.md` — outbox + tasks table reference
