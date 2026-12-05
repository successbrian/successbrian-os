# Logbeagle Setup & Architecture

**Agent:** Logbeagle (v0.2.1)
**Location:** `/home/agents/workspace/agents/logbeagle.py`
**Purpose:** Read `successbrian_os.logs`, detect anomalies, partner with Lyra + Mavity for root cause tracing
**Runs as:** systemd service (preferred) or nohup daemon via `start_logbeagle.sh`

## Installation

### Via systemd (preferred, needs sudo):

```bash
sudo cp /home/agents/workspace/agents/logbeagle.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable logbeagle.service
sudo systemctl start logbeagle.service
```

### Via nohup (fallback, no sudo needed):

```bash
bash /home/agents/workspace/agents/start_logbeagle.sh
```

## What It Checks (Every 5 Minutes)

| Check | What It Detects | Severity |
|-------|----------------|----------|
| Error spikes | >3 errors in a component in 15min | high/critical based on count |
| Silence | Previously-active component stops logging entirely | warn |
| Throughput drop | 70%+ drop in log volume hour-over-hour | warn |
| Lyra alerts | Reads Lyra's outbox messages, traces root causes | matches Lyra's severity |
| Mavity alerts | Polls file bridge at `/home/agents/workspace/bridge/mavity/` | matches Mavity's severity |

## Root Cause Tracing

For every alert, Logbeagle:
1. Looks backwards through successbrian_os.logs in 5-min windows (up to 30 min)
2. Finds related error/critical entries for the same component
3. Checks systemd journal via `journalctl -u <component>.service`
4. Assembles chronological chain of events
5. Writes full analysis to successbrian_os.outbox with target='altair'

## Partnership Diagram

Lyra (Alpha) spots -> Logbeagle traces -> Outbox -> Altair fixes -> Fleet learns
Mavity (Zero) files -> Logbeagle traces -> Outbox -> Altair fixes -> Fleet learns

## Mavity Alert Format

JSON files dropped at `/home/agents/workspace/bridge/mavity/`:
```json
{
  "source": "mavity",
  "alert_type": "cron_frozen",
  "component": "altair-cron",
  "severity": "critical",
  "details": "what happened",
  "timestamp": "ISO timestamp"
}
```

Files are processed on next 5-min cycle, moved to `bridge/mavity/processed/`.

## Log Wrappers

CLI: `python3 /home/agents/workspace/scripts/log_pg.py <level> <component> <message> [details_json]`
Cron wrapper: `bash /home/agents/workspace/scripts/log_cron_wrapper.sh <component> "<command>"`
