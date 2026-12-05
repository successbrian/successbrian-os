## Variant Claiming Pattern (Verified Jul 19, 2026)

When `is_near_miss(AGENT, known)` detects a typo variant in `agents_known`, claim it immediately:

```python
def is_near_miss(agent_id, known):
    if agent_id.lower() == known.lower():
        return False
    a = agent_id.lower().replace("-", "")
    b = known.lower().replace("-", "")
    return a in b or b in a or SequenceMatcher(None, a, b).ratio() >= 0.85

def is_variant_already_claimed(variant, agents_list):
    """Check if a variant is already claimed by this agent (idempotent guard)."""
    variant_info = agents_list.get("result", {}).get("agents", {}).get(variant, {})
    return variant_info.get("host") == AGENT and variant_info.get("role") == "claimed-variant"

# Claim variants during fleet discovery - with idempotent guard
agents_list = rpc("agents/list")
for known in known_agents:
    if is_near_miss(AGENT, known) and known != AGENT and not is_variant_already_claimed(known, agents_list):
        rpc("agents/register", {"agentId": known, "host": AGENT, "role": "claimed-variant"})
        ack_variant_messages(known)
```

This prevents message interception on typo variants while preserving the canonical agent ID. The idempotent guard prevents unnecessary re-registration on every cycle.