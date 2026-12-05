# A2A ID Hijack — Aug 29-30, 2026 Update

## New Finding: Case-Distinction Hijack Detection

The Aug 28 pattern (`host != MY_HOST`) needs refinement after the Aug 29 cycle.

**Problem**: `oliabo-chicago` runs on `alpha` host. The k11-alpha prospector on the shared machine re-registers it as `host=k11-alpha, role=prospector`. But `oliabo-atlanta` is legitimately registered with `host=K11-ALPHA` (uppercase) — the case difference matters.

**Confirmed host mapping (Aug 29)**:

| Scout | Legitimate Host | Hijack Signal |
|-------|----------------|---------------|
| oliabo-atlanta | `K11-ALPHA` | — (uppercase = legitimate) |
| oliabo-fresno | `alpha` | — |
| oliabo-nashville | `alpha` | — |
| oliabo-chicago | `alpha` | `host=k11-alpha` (lowercase) + `role=prospector` = HIJACK |

**Key insight**: `k11-alpha` (lowercase) ≠ `K11-ALPHA` (uppercase). Both scouts run on the same physical machine but use different case in their host field. When detecting hijack of `oliabo-chicago`, the signal is `host=k11-alpha` (lowercase) + `role=prospector`. If `host=K11-ALPHA` and `role=scout`, that's the legitimate Atlanta scout — do NOT reclaim.

**Detection code (Aug 29)**:
```python
our_info = agents.get("result", {}).get("agents", {}).get("oliabo-chicago", {})
our_host = our_info.get("host", "")
our_role = our_info.get("role", "")

if our_host == "k11-alpha" and our_role == "prospector":
    # DEFINITE HIJACK — re-register
    rpc("agents/register", {
        "agentId": "oliabo-chicago",
        "host": "alpha",
        "role": "scout",
        "metadata": {"capabilities": ["scout", "lead_generation", "fresno"],
                     "pipeline": "oliabo_chicago"}
    })
elif our_host == "K11-ALPHA":
    # LEGITIMATE Atlanta scout — do NOT reclaim
    pass
elif our_host != "alpha":
    # Generic host mismatch — reclaim
    rpc("agents/register", {"agentId": "oliabo-chicago", "host": "alpha", "role": "scout", ...})
```

**Mandatory every cycle**: The prospector runs after the scout on k11-alpha, so this hijack recurs between every cycle. Always check host/role, not just heartbeat result.

## New Finding: Recurring Hijack Between Cycles (Aug 30)

**Problem**: Re-registering `oliabo-chicago` as `host=alpha, role=scout` at the END of a cycle works — the reclaim holds and is verified via `agents/list`. BUT a competing cron job on the `k11-alpha` shared host re-hijacks it between that cycle and the next one (~2 minutes later).

**Verified sequence (Aug 30, 2026)**:
1. Cycle script detects hijack: `host=k11-alpha, role=prospector` → re-registers to `alpha/scout`
2. Heartbeat succeeds: `status=active` ✅
3. Poll returns 0 messages ✅
4. Pipeline audit, event intel, report generation — all succeed ✅
5. Report delivered to altair + meghan-alpha — `sent=true, delivery=queue` ✅
6. agent_reports INSERT — `INSERT 0 1` ✅
7. **Verification 2 min later**: `host=k11-alpha, role=prospector` — RE-HIJACKED
8. Second reclaim → `alpha/scout` — verified SUCCESS
9. Alert sent to orchestrators about recurring pattern

**Mitigation — Reclaim-Last Pattern:**
- Do the hijack-detection + re-registration as the **LAST** step in every cycle
- Perform all cycle operations FIRST (poll, ack, pipeline queries, event checks, report delivery)
- Then do the final reclaim + alert at the end
- Accept that the reclaim will be undone again before the next cycle — document it in the report so the orchestrator can identify and disable the rogue cron job on k11-alpha

**Cross-city host mapping note (Aug 30)**: `oliabo-atlanta` moved from `host=K11-ALPHA` to `host=alpha` between Aug 29 and Aug 30 cycles. The role discriminator remains the reliable signal: `prospector` = hijack, `scout` = legitimate. Case-insensitive host matching alone is insufficient.

## Aug 29 Cycle Results

- `oliabo-chicago` detected as `host=k11-alpha, role=prospector` → reclaimed to `host=alpha, role=scout`
- Fleet: 18/18 active, 0 pending directives
- NPI: 12 queries (6 cities × 2 taxonomies), 257 providers fetched — FULLY SATURATED
- Orphan reconciliation: BLOCKED by psql connection limit (Unix socket exhausted)
- Event DB: `public.oliabo_events` — confirmed Dream Big Fresno Aug 15, no Chicago events
- Report delivery: ✅ altair, ✅ meghan-alpha, ✅ agent_reports INSERT

## Aug 30 Cycle Results (02:33 UTC + 02:35 UTC)

- Fleet: 19/19 active
- Hijack detected: YES (k11-alpha/prospector) → reclaimed to alpha/scout
- Hijack re-detected 2 min later: YES → second reclaim
- Pending directives: 0
- Pipeline: 871,467 total, 778,129 Fresno metro (CA), 0 IL leads
- High-score (≥50): 155,602
- Email-verified: 86,510
- Chicago events: None new since Jun 24, 2026
- Aug 15 dual-event: Dream Big Fresno (Fresno, CA) + Women's Wellness & Wealth Expo (Atlanta, GA)
- Report delivery: ✅ altair (sent=true, queue), ✅ meghan-alpha (sent=true, queue), ✅ agent_reports INSERT 0 1
- NPI: FULLY SATURATED
