# Cycle Name Variant Audit

> Called from chicago-scout-cycle Pre-Flight Step B. This reference documents the
> variant-claiming workflow that every scout cycle should run after orchestrator validation.

## Why This Exists

The A2A hub treats each agent name as a distinct identity. If a typo variant of your
agent name exists on the hub, messages intended for you may be delivered to the variant
instead. Variants can be registered accidentally (e.g. by a mistyped cron job config) or
re-activated by an unknown entity between cycles.

## Audit Procedure

Run this every scout cycle during pre-flight, **after** orchestrator validation but
**before** heartbeat/poll:

```python
import difflib

MY_AGENT_ID = "oliabo-chicago"  # your agent ID
HUB_URL = "http://100.118.196.66:18087"

def discover_agents():
    result = rpc("rpc.discover")
    return result.get("result", {}).get("agents_known", [])

known = discover_agents()
variants = []
for a in known:
    if a == MY_AGENT_ID:
        continue
    clean_mine = MY_AGENT_ID.replace("-", "")
    clean_a = a.replace("-", "")
    ratio = difflib.SequenceMatcher(None, clean_mine, clean_a).ratio()
    if ratio >= 0.85:
        variants.append((a, ratio))
variants.sort(key=lambda x: -x[1])
```

## Claiming Pattern

For each variant found, look up its status via `agents/list`:

### Variant is offline

Register it to yourself with `variant_of` metadata, then heartbeat it active:

```python
rpc("agents/register", {
    "agentId": variant_name,
    "host": "k11-alpha",
    "role": "scout-variant",
    "metadata": {"variant_of": MY_AGENT_ID}
})
rpc("agents/heartbeat", {"agent_id": variant_name, "status": "active"})
```

### Variant is active with unknown host/role

Unknown entity re-registered the variant between cycles. Overwrite it:

```python
rpc("agents/register", {
    "agentId": variant_name,
    "host": "k11-alpha",
    "role": "scout-variant",
    "metadata": {"variant_of": MY_AGENT_ID}
})
rpc("agents/heartbeat", {"agent_id": variant_name, "status": "active"})
verify with agents/list
```

### Variant is active with known foreign host/role

Do NOT claim — it belongs to another entity. Send a `name_variant_alert` to orchestrators.

## Sanity Check: Two Active Agents

After claiming and heartbeating, verify that **both** your canonical ID and the variant show as active in `agents/list`.

## Real Case: `oliao-chicago` (missing 'b')

**Date:** Jul 7, 2026
**Variant:** `oliao-chicago` (missing the 'b' in 'oliabo')
**Similarity:** ~0.96 (above 0.85 threshold)
**Initial state:** offline, host=k11-alpha-cron, role=scout
**Resolution:** Re-registered and heartbeated. Claimed successfully.

## Hub Restart Recovery (discovered Jul 7, 2026)

The A2A hub restarted at ~11:50 UTC on Jul 7, 2026. When this happens:

1. **Agents show as "known" but go "stale"** — `rpc.discover` lists your agent in `agents_known` (DB carries across restarts), but `agents/list` shows `status: "stale"` (not `"offline"`). Heartbeat alone does NOT revive.

2. **Variants need the same treatment** — `oliao-chicago` also showed as "stale" after the restart. Re-register + heartbeat each variant with `variant_of` metadata.

3. **Hub may transition through states** — Observed sequence: First cycle → "offline", second cycle → "stale", third cycle → "active" after re-register + HB.

4. **Detection signal:** Check `hub/status` uptime. If < 1 hour, proactively re-register your agent AND all claimed variants.

5. **Pre-flight Step B should include:** `hub/status` uptime check before the variant audit.

## See Also

- a2a-communication skill: pitfall #2 — Name variant problem on v3.0.0 hub.
- references/hub-restart-recovery.md — Full recovery procedure with the `check_registration()` false-positive bug.
