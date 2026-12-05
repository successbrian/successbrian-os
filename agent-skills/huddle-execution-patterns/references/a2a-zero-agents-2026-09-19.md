# A2A Hub Zero-Agent Incident — 2026-09-19

## What happened
- Huddle scan returned: "Found 0 upgrade potentials"
- Daily agenda returned: header only, 0 items
- Both reported "clean" — classic silent success

## What was actually broken
- A2A hub at http://127.0.0.1:18087 returned {"agents": {}} — ZERO agents registered
- Hub service ACTIVE (systemd, PID 6163, running since Sep 2)
- Hub listening on 0.0.0.0:18087
- 2 bridge processes running (a2a-agent-bridge PID 34746, altair-a2a-bridge PID 63387) but none registering
- 3 HIGH-priority PENDING huddle requests (3-11 days stale):
  - c4415d4e: "A2A hub unhealthy" (Sep 16, targets: lyra, meghan-alpha)
  - 732a873a: "Shared campaign infrastructure as ecosystem service" (Sep 8, targets: 6 VPs)
  - 47f905c3: "Campaign flow logic decisions needed" (Sep 8, targets: 4 agents)

## Root cause
A2A hub running but has 0 registered agents despite bridges being active. All cross-agent A2A communication broken. Escalated via "A2A hub unhealthy" huddle request from Sep 16 but remains unresolved.

## Resolution path
Pending Brian's decision. Options:
1. Restart A2A hub service and verify agent re-registration
2. Check bridge configs for authentication/registration failures
3. Verify all 8 ecosystem agents can connect to hub

## Lessons captured
- huddle-management-system is USER-OWNED — cannot be patched by autonomous curation; recommend `hermes curator adopt huddle-management-system`
- huddle-execution-patterns updated with cross-check script and escalation thresholds
- agents/list curl check works in foreground but triggers security holds in cron mode (raw IP + plain HTTP)
