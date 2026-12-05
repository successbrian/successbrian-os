# Pre-Huddle A2A Ping Pattern

Deployed 2026-09-15. Automation that pings huddle participants before scheduled huddles and escalates if an agent is unresponsive.

## Architecture

- **Ping script**: ~/.hermes/scripts/huddle/pre_huddle_ping.py — sends A2A message/send directive to both agents via Node Zero hub (100.118.196.66:18087). Runs 30 min before huddle.
- **Escalation script**: ~/.hermes/scripts/huddle/pre_huddle_escalate.py — polls target agent inbox for reply; if none within check window, sends escalation message/send to Meghan-alpha. Runs 10 min after ping.
- **Cron**: 30 20 * * 2 (ping) and 40 20 * * 2 (escalate) — every Tuesday.

## Hub Selection

Always use Node Zero A2A hub (http://100.118.196.66:18087) for sending messages, NOT the local hub (http://127.0.0.1:18087). The local hub does NOT have agent registrations as of Sep 2026 — messages sent there will be stranded (delivered: "queue" but never reaching recipient).

## Script Pattern

Both scripts follow this pattern:
1. a2a("message/send", {"to": target, "from": "altair", "payload": {...}, "msg_type": "directive"})
2. a2a("agents/status", {"agentId": target}) — verify agent is active
3. Log to ~/.hermes/scripts/huddle/{name}.log
4. Use "from" not "sender" in message payload (A2A protocol requirement)

## Escalation Check

Poll the target's inbox via message/poll, check for messages from "altair" within the check window (default 10 min). Uses parse_timestamp() to handle both Unix epoch and ISO format timestamps from the hub.

## Verification Checklist

After deploying A2A cron scripts, verify:
1. Scripts parse (ast.parse)
2. Cron entries exist with correct schedule
3. Node Zero hub reachable, target agents registered
4. Second brain entry exists (topic matching deployment)
5. Agent dreams entry exists
6. Knowledge bridge entry exists
7. A2A alert/inbox files handled (note: A2A-INBOX.md auto-repopulates from knowledge_bridge deliveries)

## Important Notes

- execute_code blocks urllib.request in cron contexts — always use standalone Python scripts via terminal() for A2A calls in cron jobs
- The local A2A hub (127.0.0.1:18087) can pass health checks but have zero registered agents — always probe the registry before relying on it
- A2A-INBOX.md should be read then cleared at session startup per SOUL.md ritual; it may auto-repopulate from knowledge_bridge broadcasts
