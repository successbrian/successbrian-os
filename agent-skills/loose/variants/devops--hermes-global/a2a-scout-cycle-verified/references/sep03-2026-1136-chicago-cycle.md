# Sep 03, 2026 — 23rd Hijack Recurrence (11:36 UTC)

**Agent**: `oliabo-chicago` | **Profile**: oliabo-chicago  
**Cycle**: Sep 03, 2026 11:36 UTC (cron)  
**Template**: `chicago-a2a-cycle-aug30-curl.py` (curl-via-subprocess pattern)

## Key Findings

- **A2A Hub**: 19 known / 19 active agents. Uptime 71,824s (~19.9h).
- **Recurring hijack detected** — `oliabo-chicago` found at `host=k11-alpha, role=prospector`. Reclaimed to `host=alpha, role=scout` before heartbeat. Final reclaim applied as last action. Reclaim held post-cycle.
- **Pending directives**: 0 (none for oliabo-chicago)
- **Pipeline**: `oliabo_chicago` = **905,642 total** (+1,550 from previous cycle)
  - State breakdown: **CA 904,082 | null 1,559 | MN 1** (0 IL)
  - Growth: +1,550 from `orphan_reconciliation_sep3_2026` (1,550) + `orphan_reconciliation_sep03` (1,161 — partial cumulative)
- **Cross-pipeline state** (all scouts):
  - oliabo_fresno: 190,305 (100% CA)
  - oliabo_atlanta: 907,146 (CA 907,076, GA 53, null 16, TN 1)
  - oliabo_nashville: 935,161 (CA 935,107, null 48, null 3, MO 2, TN 1)
- **Chicago event intel**: No new Chicago/IL events since Jun 24, 2026
- **Aug 15 dual-event**: Confirmed — Dream Big Fresno (Fresno,CA) + Women's Wellness & Wealth Expo (Atlanta,GA)
- **NPI**: FULLY SATURATED — 0 new leads possible
- **Delivery**: ✅ A2A to `altair` (sent=true, queue), ✅ A2A to `meghan-alpha` (sent=true, queue), ✅ `agent_reports` INSERT 0 1 via `memory_writer` TCP

## New Observations This Cycle

### 1. Null State Value in pipelines.state
The `SELECT state, COUNT(*) FROM people.pipelines WHERE pipeline = '...' GROUP BY state` query
returns NULL as a bare value (no quotes, just empty between pipes: `|1559`). This is a **distinct
category from out-of-state contamination** — it represents rows where the `state` column itself
is NULL, not where it has a non-CA value.

**Implication for cross-promo assessment**: The "OOS contamination" metric in earlier cycles
(typically 461 in oliabo_fresno) conflates NULL state with non-CA states. When a row has
NULL state, it cannot be used for cross-promo to ANY state. Future cross-promo assessment
should explicitly separate: (a) target-state count, (b) non-target non-null states,
(c) null state (unusable).

**Verified counts (Sep 03, 2026)**:
- oliabo_chicago: CA 904,082 / null 1,559 / MN 1
- oliabo_atlanta: CA 907,076 / null 16 / GA 53 / TN 1
- oliabo_nashville: CA 935,107 / null 48 / null 3 / MO 2 / TN 1
  - Note: nashville has TWO null buckets (48 and 3) — likely different entry methods
    with different null-handling behavior in the source

### 2. Cross-City Host Normalization Complete
All 4 city scouts now show `host=alpha, role=scout` (lowercase) on the hub. This is a change
from the Aug 29 cross-city host mapping reference, where `K11-ALPHA` (uppercase) was still
appearing for oliabo-atlanta. The k11-alpha host no longer appears in the city scout
roster — only in the hijack signature on oliabo-chicago.

**Implication for hijack detection**: The cross-city host mapping reference
(`aug29-2026-cross-city-host-mapping.md`) is now stale for the legitimate scout roster.
The hijack signature remains `k11-alpha/prospector` (lowercase host, prospector role) on
oliabo-chicago. Update the cross-city host mapping reference accordingly.

### 3. Concurrent Orphan Reconciliation
The entry_method breakdown shows `orphan_reconciliation_sep3_2026` and `orphan_reconciliation_sep03`
running on the same day (Sep 03). This is the same pattern observed on Aug 28-31 where multiple
orphan reconciliation cycles ran in parallel. Pipeline growth of +1,550 in one cycle is consistent
with this pattern.

## Hijack Pattern

- 23rd recurrence of k11-alpha/prospector hijack on `oliabo-chicago`
- Reclaim-last pattern applied successfully
- Host field post-reclaim held `alpha` (no K11-ALPHA reversion this cycle — first observed)
- A2A message routing unaffected by host field value
