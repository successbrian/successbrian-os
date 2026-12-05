# Lyra / Mavity / Logbeagle Partnership — Three-Way Watch Protocol

Established Jul 22, 2026. Three agents across two nodes watching the ecosystem together.

## The Three Watch Layers

| Agent | Node | Watches | Mechanism |
|-------|------|---------|-----------|
| **Lyra** | Alpha | Systemd services, pipeline health | Writes cycle reports to successbrian_os.outbox + altair.knowledge_bridge every ~3min |
| **Mavity** | Zero | Cron scheduler, gateway uptime, cross-node connectivity | Writes JSON alerts to file bridge at `/home/agents/workspace/bridge/mavity/` |
| **Logbeagle** | Alpha | successbrian_os.logs — error spikes, silence, throughput drops | Polls outbox for Lyra alerts + file bridge for Mavity alerts, traces root causes, writes analysis to outbox |

## Alert Flow

```
Lyra: "SearXNG systemd unit is inactive"
  → writes to successbrian_os.outbox (target='all')
  → Logbeagle reads it on next 5-min cycle
  → Logbeagle queries successbrian_os.logs for SearXNG history (30-min windows backwards)
  → Logbeagle checks systemd journal: journalctl -u searxng-worker.service
  → Logbeagle writes to outbox: "Lyra spotted SearXNG down. Root cause chain: [log entries before crash]"
  → Altair reads analysis, fixes root cause
  → Fleet learns

Mavity: "Cron scheduler frozen — 4 jobs missed last 15 min"
  → writes JSON to /home/agents/workspace/bridge/mavity/mavity_alert_<ts>.json
  → Logbeagle polls directory, reads file, moves to processed/
  → Logbeagle traces cause
  → Writes to outbox tagged for Altair
```

## The Partnership Protocol

**Lyra writes to:** `successbrian_os.outbox` with source_agent='lyra', message_type='alert'
**Mavity writes to:** File bridge at `/home/agents/workspace/bridge/mavity/` as JSON
**Logbeagle reads from:** Both outbox + file bridge
**Logbeagle writes to:** `successbrian_os.outbox` with source_agent='logbeagle', target_agent='altair'
**Altair reads from:** Outbox at next session start

## Logbeagle's Analysis Chain

For every alert, Logbeagle traces backwards through successbrian_os.logs in 5-min windows up to 30 minutes before the alert:
1. Queries logs window: `successbrian_os.logs WHERE created_at BETWEEN (alert_time - 30min) AND alert_time`
2. Filters for same component or error/critical levels
3. Checks systemd journal via `journalctl -u <component>.service --since "30 min ago"`
4. Assembles chain: `[time] component [level] message` in chronological order
5. Writes to outbox: full chain including Lyra/Mavity's original alert

## Mavity File Bridge

**Directory:** `/home/agents/workspace/bridge/mavity/`
**Format:** Single JSON file per alert
**Processing:** Logbeagle moves files to `bridge/mavity/processed/` after reading
**Schema:**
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

## Coverage Summary

| Symptom | Who Spots It | Who Traces It | Who Fixes It |
|---------|-------------|---------------|--------------|
| Systemd service inactive | Lyra | Logbeagle | Altair |
| Cron scheduler frozen | Mavity | Logbeagle | Altair |
| Pipeline stall (no completions) | Lyra + Watchdog | Logbeagle | Altair |
| Error spike in component logs | Logbeagle | Logbeagle (self) | Altair |
| Component goes silent | Logbeagle | Logbeagle (self) | Altair |
| Gateway down on Zero | Mavity | Logbeagle | Altair (SSH jump) |
| Gateway down on Alpha | Lyra | Logbeagle | Altair (systemd restart) |

## File Locations

| File | Path |
|------|------|
| Logbeagle agent | `/home/agents/workspace/agents/logbeagle.py` |
| Logbeagle systemd unit | `/home/agents/workspace/agents/logbeagle.service` |
| Logbeagle start script | `/home/agents/workspace/agents/start_logbeagle.sh` |
| CLI log wrapper | `/home/agents/workspace/scripts/log_pg.py` |
| Cron log wrapper | `/home/agents/workspace/scripts/log_cron_wrapper.sh` |
| Mavity file bridge | `/home/agents/workspace/bridge/mavity/` |
| Ecosystem ritual doc | `/home/agents/workspace/bridge/rituals/ecosystem-ritual.md` |
