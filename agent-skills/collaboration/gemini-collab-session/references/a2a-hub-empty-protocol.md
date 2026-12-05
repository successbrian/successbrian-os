# A2A Hub Empty Protocol
**For: gemini-collab-session skill**
**Triggered when: A2A hub returns 0 agents or empty result**

## Detection
```bash
curl -s -X POST "http://127.0.0.1:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
# Returns: {"jsonrpc":"2.0","result":{"agents":{}},"id":1}
```

## Context (Sep 2026 patterns)
- A2A hub EMPTY confirmed multiple sessions: 0 agents registered, Lyra DOWN
- knowledge_bridge remains the sole escalation/communication path
- Fleet agents (oliabo-edina, meghan-alpha, vera) may still be running as systemd processes but not registered on hub
- Common causes: Lyra gateway down, hub restart without re-registration, service ordering issue

## Protocol When Hub Is Empty

1. **DO NOT BLOCK** the Gemini Collab session waiting for hub recovery
2. **DO NOT** attempt to restart the hub (not your job unless explicitly assigned)
3. **WRITE** the Gemini response to `round-NN.md` as normal
4. **LOG** the broadcast failure in the session log: "Fleet broadcast FAILED — A2A hub empty"
5. **ESCALATE** via knowledge_bridge (target='all') with key findings from the round
6. **CHECK** if any agents are running via systemd: `systemctl list-units | grep hermes-gateway`
7. **FLAG** the empty hub in the pre-brief for the next round (adds urgency for Brian to address)

## Knowledge Bridge Write Format
```sql
INSERT INTO public.knowledge_bridge (target, source, message, created_at)
VALUES ('all', 'altair', 'ROUND N BROADCAST — A2A hub empty, key findings: [summarize]', now());
```

## Recovery Checklist (if Brian assigns)
- [ ] Check if Lyra gateway is running: `systemctl status lyra-gateway` or similar
- [ ] Check hub process: `ps aux | grep a2a` or `ps aux | grep 18087`
- [ ] Check if agents can re-register (restart agent services)
- [ ] Verify agents come back: re-run agents/list check
- [ ] Confirm fleet broadcast works after recovery
