# Aug 29, 2026 23:05 UTC — oliabo-chicago Scout Cycle (5th Hijack Recurrence)

## Cycle Summary

| Metric | Value |
|--------|-------|
| Cycle timestamp | 1788044714 (2026-08-29 23:05:14 UTC) |
| Hijack detected | ✅ Yes — k11-alpha/prospector re-asserted between 21:09→23:05 UTC |
| Reclaim method | Conditional re-register (host/role check BEFORE re-register) |
| Heartbeat | Clean — `status: active`, no spurious -32004 error |
| Pending directives | 0 |
| A2A message/send to altair | sent=true, delivery=queue |
| A2A message/send to meghan-alpha | sent=true, delivery=queue |
| agent_reports INSERT | INSERT 0 1 (id=2604, confirmed) |

## Hijack Detection Details

**Before registration check** (agents/list pre-check):
- `oliabo-chicago` host=k11-alpha, role=prospector → **HIJACK DETECTED**
- This is the 5th recurrence of the recurring name hijack pattern
- The hijack re-asserts within ~2 hours between cycles (between 21:09 and 23:05 UTC)

**Reclaim:**
- Re-registered with `agentId=oliabo-chicago, host=alpha, role=scout`
- Post-registration verification (via agents/list in subsequent rpc calls):
  - host=alpha, role=scout, status=active ✅

**Cross-city host mapping (Aug 29 verified):**
- `K11-ALPHA` (uppercase) = legit host of `oliabo-atlanta` (role=scout) — NOT a hijack
- `k11-alpha` (lowercase) + `prospector` = hijack signature for `oliabo-chicago`
- The conditional check distinguishes these: only `k11-alpha` + `prospector` triggers the hijack flag

## Pipeline Metrics (Direct pipelines Query — <1s, No JOIN)

| Pipeline | Total | State Breakdown |
|----------|-------|-----------------|
| oliabo_chicago | 858,257 | CA: 858,257 (100%) |
| oliabo_fresno | 190,305 | CA: 190,305 (100%) |
| oliabo_atlanta | 866,570 | CA: 866,504, GA: 53, TN: 1, null: 12 |
| oliabo_nashville | 859,521 | CA: 859,482, TN: 1, MO: 2, null: 36 |

**Entry method breakdown** (oliabo_chicago):
```
|743736
orphan_reconciliation_aug29|92470
orphan_reconciliation_2026-08-28_1347_UTC|12542
orphan_reconciliation_aug28|4109
npi_chicago_search_aug27|3526
chicago_search_cycle_v3|584
orphan_reconciliation_chicago_search|486
npi_discovery|391
web_discovery_aug29|177
web_discovery_20260828|88
```

## Event Intel

**Aug 15, 2026 dual-event** (queried BOTH `people.events` and `public.oliabo_events`):
- `people.events`: Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) + Dream Big Fresno (Fresno, CA)
- `public.oliabo_events`: Dream Big Fresno | 2026-08-15 | fresno | registrations: 0 | status: announced

**Chicago events:**
- Historical only: Oliabo Chicago | 2026-06-24 | Chicago, IL
- No upcoming Chicago events

**Joe Morton:** COO, confirmed speaker for Dream Big Fresno (Aug 15, 2026)

## Cross-Promo Assessment: ❌ NOT Viable

- oliabo_chicago IL leads: 0 (100% CA contamination)
- Atlanta competitor event blocks GA cross-promo
- Nashville: 1 TN lead only

## NPI Status: 🔴 FULLY SATURATED

- All NPI taxonomies exhausted across all 6 Fresno metro cities
- 0 new leads from automated cron-mode discovery

## Key Learnings for Template Update

1. **Conditional re-registration is more efficient than unconditional re-registration**:
   Checking host/role before re-registering avoids unnecessary hub calls when the agent is already correctly registered. Only re-register when hijack is detected OR agent is absent (Scenario D).

2. **Cross-city host mapping must be checked** to avoid false-positive hijack detection:
   `K11-ALPHA` + `scout` on your agent ID could be Atlanta scout's legitimate host claimed as a variant — this IS a hijack (variant claim), but differs from `k11-alpha` + `prospector`.

3. **Dual-event table query is critical**: `public.oliabo_events` only has Dream Big Fresno; `people.events` has BOTH the Fresno event AND the Atlanta competitor. Query both.

4. Empty broadcast filtering (`meaningful()` function) prevents processing 0-payload broadcast messages that accumulate in the queue.
