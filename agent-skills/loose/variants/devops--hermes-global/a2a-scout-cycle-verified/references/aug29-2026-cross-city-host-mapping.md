# Cross-City Host Mapping — Aug 29, 2026 (Verified)

## Host-to-Scout Assignment

| Host | Scout | Role | Status | Notes |
|------|-------|------|--------|-------|
| `K11-ALPHA` | `oliabo-atlanta` | scout | LEGITIMATE | Verified Aug 29 02:03 UTC cycle |
| `alpha` | `oliabo-atlanta` | scout | LEGITIMATE | Verified Aug 30 05:35 UTC cycle — host FLIPS between K11-ALPHA and alpha |
| `alpha` | `oliabo-fresno` | scout | LEGITIMATE | — |
| `alpha` | `oliabo-nashville` | scout | LEGITIMATE | — |
| `alpha` | `oliabo-chicago` | scout | LEGITIMATE | Reclaimed each cycle |
| `k11-alpha` | (none) | prospector | **HIJACKER** | Claims `oliabo-chicago` as variant |

## Fluidity Note (Aug 30, 2026 — Verified)

`oliabo-atlanta` host field has been observed FLIPPING between `K11-ALPHA` (uppercase, Aug 29) and `alpha` (lowercase, Aug 30) across cycles. BOTH are legitimate — the host field is NOT a reliable discriminator for cross-city scouts. **Only the ROLE is the reliable signal**: `role=scout` = legitimate; `role=prospector` on your own agent ID = the actual hijack.

## Hijack Signature

The hijack is **specifically**:
- Host: `k11-alpha` (lowercase)
- Role: `prospector`
- Agent ID: `oliabo-chicago`

A host mismatch to `K11-ALPHA` with `role=scout` is **NOT** a hijack — it's the legitimate Atlanta scout.

## Detection Logic (Python)

```python
def is_hijack(my_info, my_host, my_role):
    """Return True only for actual hijack, not legitimate cross-city host."""
    if not my_info:
        return False
    their_host = my_info.get("host", "")
    their_role = my_info.get("role", "")
    
    # Legitimate: Atlanta on K11-ALPHA
    if their_host.lower() == "k11-alpha" and their_role == "scout":
        return False  # This is oliabo-atlanta, not a hijack
    
    # Hijack: k11-alpha + prospector on our ID
    if their_host.lower() == "k11-alpha" and their_role == "prospector":
        return True
    
    # Any other host/role mismatch
    return their_host != my_host or their_role != my_role
```

## Observed Recurrence Pattern

- Cycle N: Reclaim at start → `host=alpha, role=scout` ✅
- Between cycles: `k11-alpha/prospector` re-asserts claim (~20s after cycle ends)
- Cycle N+1: Must reclaim again at start

The reclaim is effective for the **full duration of the cycle** (all A2A sends succeed), but does not persist between cycles. Every cycle MUST begin with the host/role check + reclaim.