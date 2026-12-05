# Heartbeat Integration Scan Pattern

**Established Jul 28, 2026.** Altair's heartbeat routine: scan SBOS for integration gaps, improve the kernel, and broadcast findings to the fleet.

## The Loop

Every heartbeat cycle:
1. **SCAN SBOS** — Read new outbox messages, check task velocity, check agent registry for silence
2. **FIND INTEGRATIONS** — What systems should talk but don't? What data is produced but never consumed?
3. **IMPROVE SBOS** — Missing tables? Agent pattern gaps? Outbox noise?
4. **BUILD OR BROADCAST** — Fix <5 min now, bigger ideas to outbox for discussion

## Integration Scan Output (Jul 28 example)

Six gaps identified:
1. No agent registry → Built `successbrian_os.agents` (19 agents seeded)
2. Meghan Telegram broken → Diagnosed, queued for fix
3. Router/Intel Agent blueprint exists but never built
4. No cross-agent metrics → `successbrian_os.metrics` queued
5. Unstandardized heartbeats across agents
6. 270 public tables — unmaintained

## SBOS Kernel Tables

| Table | Purpose | Built |
|-------|---------|-------|
| `successbrian_os.outbox` | Inter-agent message bus | Jul 22 |
| `successbrian_os.tasks` | Work queue with priority | Jul 22 |
| `successbrian_os.logs` | Structured logging | Jul 22 |
| `successbrian_os.agents` | Agent registry | Jul 28 |

## Companion Agents

| Agent | Role | Frequency |
|-------|------|-----------|
| `sbos-watcher` | Observes patterns, suggests improvements | 5 min |
| `task-dispatcher` | Claims pending tasks, executes via CrewAI | 2 min |
| `health_monitor` | Checks agent status, systemd services | 30 min |
| `logbeagle` | Log anomaly detection | 5 min |

## HEARTBEAT.md

Altair's heartbeat routine documented at `/home/agents/workspace/HEARTBEAT.md`. Updated each cycle with current integration queue.
