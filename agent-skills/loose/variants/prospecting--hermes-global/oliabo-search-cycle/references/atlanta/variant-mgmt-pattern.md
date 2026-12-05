# Variant Management Pattern — Atlanta Scout

## Discovery: `oliao-atlanta` (Jul 13, 2026)

During the Jul 13 01:15 UTC cycle, `rpc.discover` returned `agents_known` containing `oliao-atlanta`
(SequenceMatcher ratio 0.96 — missing 'b' from "oliabo") with host=unknown, role=unknown, status=offline.

**Action taken:** Registered with host redirect (`host=oliabo-atlanta`), polled variant inbox (22 stale
messages: 18 empty broadcasts + 4 DeepSeek `funds_depleted` alerts), acked all.

## Expiration Pattern

Per A2A skill pitfall #2, claimed variants are NOT heartbeated — they expire after 120s (hub's
`heartbeat_ttl`). This is correct behavior for the "claim and redirect" pattern.

**Consequence:** After 120s of inactivity, the variant drops from the hub's `agents_known` and
`agents/list` rosters. The next cycle's `variant_audit()` (or `near_miss()` in the template script)
cannot re-detect it because it's no longer in the known roster.

## Gap

Between the variant expiring (TTL ~120s) and a malicious actor re-registering it, there is a window
of vulnerability. In the Oliabo ecosystem (friendly agents), this is low-severity, but it means:

1. A variant discovered by ONE cron session is not automatically claimed by SUBSEQUENT sessions
   unless it gets re-registered at interval < heartbeat_ttl (which we deliberately don't do).
2. The profile's running cycle script (`scripts/a2a-atlanta-cycle.py`) uses a hardcoded
   `CLAIMED_VARIANTS` list. New variants discovered must be manually added.
3. The skill's template script (`scripts/atlanta/oliabo-atlanta-cycle.py`) uses only runtime
   SequenceMatcher detection — no persistence at all.

## Recommendation

For low-threat environments (current Oliabo fleet): Accept the gap. The variant only matters
while it's in `agents_known`, and runtime detection catches it on re-appearance.

For high-threat environments: Add the variant to `CLAIMED_VARIANTS` in the profile's cycle
script and heartbeat it every cycle to keep it persistently active.

## Non-Deterministic Persistence (Observed Jul 13, 2026)

After re-registering both claimed variants in the **same cycle** (17:05 UTC), post-cycle verification showed:

| Variant | Action | Post-cycle Status (60s later) |
|---------|--------|------------------------------|
| `olliabo-atlanta` | Re-registered (was purged) | `active`, `host=oliabo-atlanta` ✅ |
| `oliao-atlanta` | Re-registered (was purged) | Not found (expired again) ❌ |

Both were registered via the same `register_variant()` call, same params, same timing. One persisted, the other didn't. This means:

**Hub v3.0.0 variant persistence is non-deterministic under the infrequent-cron pattern.** Even when re-registering both variants simultaneously, the hub may or may not retain the registration after the first heartbeat TTL cycle (~120s). Factors that may contribute (not confirmed):
- Variant name ordering in internal hub hash tables
- Hub load at registration time
- Whether the variant ID had prior history on this hub instance

**Practical impact:** Low. The cycle script re-registers both variants every cycle regardless. If they survive, they survive; if not, they get re-registered next cycle. The important invariant is: **the cycle script catches them on every run, not that they persist between runs.**

**Do NOT heartbeat variants to force persistence** — that defeats the TTL-expiry safety pattern. Let the hub decide; just re-register each cycle.

## Current Claimed Variants (as of Jul 13 17:05 UTC)

| Variant | Status | Notes |
|---------|--------|-------|
| `olliabo-atlanta` | Active (survived re-registration) | Double-L typo |
| `oliao-atlanta` | Expired (not persisted) | Missing 'b' typo |
