---
name: sbos-agent-integration
description: Extend Hermes Agents with SBOS integrations, never replace.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Agent Integration

Use when: Add SBOS capabilities to existing Hermes Agent (Lyra, Meghan, Altair).

## Principle: Keep Agent Intact

Hermes Agent stays as-is. Code SBOS integrations on top via fork+extension, never replace.

## Architecture

Hermes Core → Agent Profile → SBOS Layer (scripts/sbos/)

## Process

1. Create `scripts/sbos/` dir
2. Build modules: sbos_db, health_check, fix_registry, systemd_control, gateway_control, kanban_operate, config_operate, alert_escalate, automation_loop, lyra_15min_health
3. Create .service + .timer systemd files
4. Update SOUL.md MODE sections with SBOS tool names
5. Deploy: `sudo bash deploy_<agent>-sbos.sh`

## Patterns

- DB via sbos_db.py (pgBouncer, PGPASSWORD env, pool)
- Mock sbos_db for syntax testing modules standalone
- SOUL.md MODE A should use SBOS tools, not raw systemctl/psql
- "Chief of Staff" pattern: Agent = brain, SBOS daemons = hands

## Schema Pitfalls

- sbostasks: `worker_type` (not delegation_worker_type), `initiative_id` (not source_entity_type)
- task_type ∈ {goal_step, standalone, recurring, cron, n8n_workflow, n8n_node}
- source_entity_type ∈ {goal, project, initiative, cron, n8n, manual, agent, task, todo, n8n-goal}
- priority: INTEGER 1-10
- graph_nodes uses `kind` (not type); ∈ {activity, revenue_stream, operation, build, gate, audience, campaign, channel, content}
- Always ON CONFLICT DO NOTHING/DO UPDATE for idempotency

## File Locations
Modules: ~/.hermes/profiles/<agent>/scripts/sbos/ | Services: same dir | Deploy: /home/successbrian/deploy_<agent>-sbos.sh | Docs: /home/successbrian/<agent>-SBOS-INTEGRATION.md
