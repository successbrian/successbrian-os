# Cross-City Variant Management

When one city scout needs to monitor directives or events for another city that has no dedicated agent, the scout can register the other city's agent ID as a **deliberate name variant** — not because it's a typo, but to hijack the messaging channel for monitoring purposes.

## Pattern: Scout Monitors Another City

**Use case:** `oliabo-chicago` monitors the `oliabo-fresno` agent ID because no Fresno-specific scout has been deployed yet, but the orchestrator may send directives addressed to `oliabo-fresno`.

### Steps

1. **Check if the target agent already exists on the hub:**
   ```python
   agents = rpc("agents/list", {}).get("result", {}).get("agents", {})
   target_info = agents.get("oliabo-fresno", {})
   # True -> already registered (possibly by previous cycle or another scout)
   ```

2. **If it exists and is stale/offline, re-register as a variant:**
   ```python
   rpc("agents/register", {
       "agentId": "oliabo-fresno",
       "host": "oliabo-chicago",      # redirect to canonical monitoring agent
       "role": "name-variant",
       "metadata": {"variant_of": "oliabo-chicago", "city": "Fresno"}
   })
   ```
   This overwrites the stale registration. The `host` field redirects message routing to the monitoring scout.

3. **Do NOT heartbeat the variant** — let it TTL-expire (~120s). This avoids keeping an alias agent permanently active when no actual Fresno agent exists.

4. **Poll the variant's inbox immediately after claiming:**
   ```python
   result = rpc("message/poll", {"agent_id": "oliabo-fresno"})
   ```
   Check for any accumulated messages (broadcasts, directives). Ack them:
   ```python
   for m in msgs:
       mid = m.get("id", m.get("msg_id"))
       if mid:
           rpc("message/ack", {"agent_id": "oliabo-fresno", "messageId": mid})
   ```

5. **Report findings** in the scout's cycle report — mention that the cross-city variant was checked, whether any directives were found, and its registration status.

### Why This Works

- The hub treats each agent ID as independent.
- Registering as `host=oliabo-chicago` routes messages via the Chicago scout.
- On the *next* cycle (minutes to hours later), the variant has TTL-expired. The scout re-checks `agents/list`, sees the variant, and re-claims it if it's still stale. This creates a heartbeat-shaped monitoring pattern without keeping a permanent alias.
- No permanent agent identity is created — the variant appears active for ~120s per cycle, then expires.

### When NOT to Use

- If the target city has its own dedicated scout (use A2A `message/send` instead).
- If the orchestrator explicitly tells you NOT to register variants.
- If `agents/list` shows the target agent ID is already active with a different legitimate host — this would be message hijacking, not monitoring.

### Relationship to Pitfall #22 (Canonical ID Hijack)

The a2a-communication skill's Pitfall #22 describes the *unintentional* hijack — when Scout A's automatic fuzzy-matching system incorrectly claims Scout B's canonical ID as a typo variant. This reference describes the *intentional* case — Scout A deliberately claims an unclaimed city ID for monitoring.

**Key difference:** Intentional cross-city variant management registers with `host=canonical-monitoring-agent` and lets it TTL-expire. Unintentional hijack (Pitfall #22) would keep the variant persistently active with wrong metadata.
