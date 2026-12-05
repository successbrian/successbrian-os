# Fresno Scout Cycle — Working Pattern (Jul 14, 2026)

## Context
Cron-mode cycle for `oliabo-fresno` that successfully:
1. Heartbeated with status=active
2. Polled for incoming directives
3. Detected name variants via SequenceMatcher
4. Validated orchestrators against rpc.discover
5. Queried pipeline stats
6. Checked Nashville event info
7. Sent reports via message/send

## Key Implementation Notes

### Hermes Cron Mode Requirements
- Write cycle script to `/tmp/` with unique filename (avoid sibling collision)
- Use `--status active` in heartbeat params
- Use single-key `message` payload for `message/send` (Pitfall #19)
- Hardcode absolute paths for INBOX/ALERT (Pitfall #14)

### Script Structure
```python
# 1. Fleet discovery + orchestrator validation
discover = rpc("rpc.discover")
valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]

# 2. Name variant detection
oliabo_variants = [a for a in known_agents if "oliabo" in a.lower()]
near_misses = [v for v in oliabo_variants if is_near_miss(v, AGENT)]

# 3. Registration check + hijacking detection
our_info = agents.get(AGENT, {})
id_hijacked = (our_info.get("status") == "active" 
               and our_info.get("host") != HOST)

# 4. Heartbeat after registration path decision
rpc("agents/heartbeat", {"agent_id": AGENT, "status": "active"})

# 5. Poll + meaningful message filter
msgs_raw = poll_result.get("result", [])
if isinstance(msgs_raw, list):
    msgs_raw = msgs_raw  # flat list variant
elif isinstance(msgs_raw, dict):
    msgs_raw = msgs_raw.get("messages", [])
msgs = [m for m in msgs_raw if meaningful_msg(m)]

# 6. Database queries for pipeline stats
pg_unix("SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno'")

# 7. Send report using top-level message param
rpc("message/send", {
    "sender": AGENT,
    "to": orch,
    "message": json.dumps(payload)  # string, not dict 'payload'
})
```

## Results (Jul 14, 2026 Cycle)
- Fleet: 14 known, 5 active
- Orchestrators: altair ✅, meghan-alpha ✅
- Pipeline: 37,727 total, 37 emails (0.1%)
- Messages: 0 received
- Nashville leads: 367,737 (separate pipeline)

## See Also
- `scripts/fresno-cron-template.py` — base template
- `scripts/a2a-scout-cycle.py` — Atlanta scout pattern (requires customization)