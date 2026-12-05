# SBOS Watcher Agent Pattern (Jul 28, 2026)

Custom Python agent that watches the ecosystem and suggests improvements.

## Architecture

- Single Python file: `sbos_watcher.py`
- Systemd service with Restart=always
- Polls every 5 minutes
- Reads: successbrian_os.outbox, successbrian_os.tasks
- Writes observations + suggestions to successbrian_os.outbox as `source_agent='sbos-watcher'`

## Capabilities

1. **Outbox scanning** — tracks all new messages since last poll
2. **Agent velocity** — detects STUCK (pending>5, zero active), IDLE (all done, no new), BLOCKED
3. **Silence detection** — flags agents with no outbox activity in 6+ hours (only those active in last 7 days)
4. **Recurring patterns** — detects subjects appearing >3 times in 24h at high/critical priority
5. **Cross-agent gaps** — flags agent pairs that should communicate but haven't in 24h

## Improvement Loop

Each heartbeat, Altair improves the watcher based on ecosystem flow. v1.0 was noisy (25 false silence pings). v1.1 added 7-day recency filter and fixed garbled suggestion text. Future improvements should target noise reduction and pattern recognition accuracy.

## State File

`~/.hermes/profiles/altair/state/sbos_watcher.json` — persists last_observation_id, known_patterns, suggestions_made (last 100), lessons_learned.

## Integration

Runs alongside health_monitor.py (systemd services + agent_daily_status checks) and logbeagle (log anomaly detection). Three-layer ecosystem awareness: watcher sees patterns, health_monitor checks vitals, logbeagle catches anomalies.
