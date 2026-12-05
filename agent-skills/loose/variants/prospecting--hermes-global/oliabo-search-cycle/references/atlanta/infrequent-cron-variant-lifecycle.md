# Infrequent-Cron Variant Lifecycle

## Context

Atlanta's pipeline cron runs on an **infrequent schedule** (minutes-to-hours apart, not every 2 minutes). At this cadence, the hub's 120s heartbeat TTL always expires between cycles. The standard "discover → claim → heartbeat-every-cycle" paradigm (documented in `a2a-communication` pitfall #2) does not apply — variants cannot stay persistently active without heartbeats.

Instead, Atlanta uses a **re-register → check → expire** cycle:

```
Cycle N:   Re-register variants → check inbox → clear → stop (no heartbeat)
           ── variants expire after ~120s ──►
Cycle N+1: Re-register again → check inbox → clear → stop
```

## Lifecycle States per Cycle

### Phase 1: Detection (Step 0 — Hub Telemetry)

The variant starts the cycle in one of three states relative to the hub:

| State | Signal | Cause | Action |
|-------|--------|-------|--------|
| `active` | `agents_list[vname].status == "active"` | Another agent is heartbeating it, or it was just re-registered this cycle | LET 120s TTL expire; no action needed this cycle |
| `offline` / `stale` | `agents_list[vname].status in ("offline", "stale")` | TTL expired naturally; variant still in hub roster | Re-register with host=AGENT; check inbox; clear |
| `not_found` | `agents_list.get(vname, {})` returns empty | Fully purged from hub roster (beyond TTL expiry, removed from known_agents) | Register fresh; check inbox; clear |

### Phase 2: Registration (Step 0b — Variant Management)

Use `register_variant()` which passes `host=AGENT` — this is the reliable redirect on hub v3.0.0 (metadata may not persist but host field does). See `a2a-communication` pitfall #2, section "Host redirect is more reliable than metadata."

```python
register_variant(vname)  # agentId=vname, host=AGENT, role="name-variant"
```

### Phase 3: Inbox Check

After re-registration, immediately poll the variant's inbox. The variant may have accumulated messages while it was unregistered (empty broadcasts, watchdog-node-zero alerts, misdirected orchestrator messages). Poll and ack:

```python
vpoll = poll_variant(vname)  # uses snake_case agent_id
vmsgs = vpoll.get("result", [])  # handle list vs dict shape
for vm in vmsgs:
    vid = vm.get("id", vm.get("msg_id", ""))
    if vid:
        ack_variant_message(vname, vid)  # uses camelCase messageId
```

**Critical:** Use `messageId` (camelCase) not `msg_ids` (snake_case) for variant acks. On hub v3.0.0, `msg_ids` silently acknowledges without removing the message from the queue. See `a2a-communication` pitfall #2, section "⚠️ Variant ack requires messageId (camelCase)."

### Phase 4: No Heartbeat

Do NOT heartbeat the variant. The 120s TTL is the desired behavior — it lets the variant naturally expire from the roster until the next cycle. Heartbeating would keep it persistently active and consume unnecessary hub resources.

## Why Re-Register Every Cycle?

For infrequent-cron agents, there are two distinct expiration modes:

1. **TTL expiry** (~120s after last heartbeat): The variant goes from `active` → `offline` in `agents/list`. The hub still knows about it. If another cycle arrives within ~120s of expiry, the variant is `offline` — not `not_found`.

2. **Roster purge** (sometime after TTL expiry): The variant is fully removed from the hub's in-memory roster. It no longer appears in `rpc.discover`'s `agents_known` array, and `agents/list` returns `{}` for it. This is `not_found`.

For cycles spaced minutes or hours apart, the variant will always be in the `not_found` state. Re-registration on every cycle is correct and idempotent.

## Tracking the Variant List

The `CLAIMED_VARIANTS` set in the script header acts as the single source of truth:

```python
CLAIMED_VARIANTS = {"oliao-atlanta", "olliabo-atlanta"}
```

When a new variant is discovered and claimed, add it here. The variant management loop in Step 0b will automatically:
- Register it on every cycle
- Keep it off the near-miss alert list
- Clear its inbox

When a variant asset needs to be permanently retired, remove it from CLAIMED_VARIANTS. The script will stop re-registering it and the hub will eventually purge it completely.

## Relation to Existing Docs

- The `a2a-communication` skill pitfall #2 covers the general variant claiming pattern and TTL behaviour.
- The `atlanta/variant-mgmt-pattern.md` reference covers the initial discovery → claim protocol.
- This reference documents the **ongoing per-cycle maintenance** pattern unique to infrequent-cron city scouts.
