# Aug 26, 2026 Fresno Scout Cycle Execution — Verified Findings (v2)

## Cycle Overview

Autonomous A2A cycle for `oliabo-fresno` executed in cron mode via file-based script pattern. Full cycle: fleet discovery → hub re-registration → heartbeat → poll → DB metrics → Chicago event intel → report delivery to orchestrators.

## A2A Hub Status (Live)

- **oliabo-fresno**: Registered, active, host=alpha, role=scout, heartbeat TTL=300s
- **Fleet**: 17 known, 17 active agents (up from 12 known / 10 active in Jul 27 reference)
- **No pending directives** for oliabo-fresno
- **Reports delivered**: altair ✅, meghan-alpha ✅, lyra ✅ (all queued)
- **Hub uptime**: ~7.8 days (healthy)
- **Hub messages**: 846 acknowledged, 12 failed, 4 pending

## Cross-City Scout Status (Verified Aug 26, 2026 — Updated)

| Scout | Hub Status | Host | Role | In agents_known | Notes |
|-------|-----------|------|------|-----------------|-------|
| oliabo-atlanta | ✅ Active | alpha | scout | Yes | Was NOT REGISTERED (Jul 27) |
| oliabo-nashville | ✅ Active | localhost | scout | Yes | Was NOT REGISTERED (Jul 27) |
| oliabo-chicago | ❌ Not registered | — | — | No | Scenario D: purged from roster |

**Change from Aug 26 reference (v1):** The v1 reference stated Atlanta and Nashville were "REGISTERED" — this cycle confirms they are fully **Active** with correct host/role metadata. No hijack detected on oliabo-fresno (host=alpha, role=scout confirmed).

## ⚠️ Critical Finding: Cross-City Pipeline Contamination Scale

All cross-city scout pipelines in `people_unified` contain **hundreds of thousands of CA leads each** — this is a massive scale-up from previously documented counts:

| Pipeline | Total Leads | State Breakdown |
|----------|------------|-----------------|
| `oliabo_chicago` | **743,525** | 100% CA (0 IL leads) |
| `oliabo_nashville` | **842,896** | 841,888 CA, 7 MN, 3 empty, 1 TN |
| `oliabo_atlanta` | **832,103** | (not state-broken down this cycle) |
| `oliabo_fresno` | 1,700 | 100% CA (curated subset) |

**Key insight:** The `oliabo_chicago` pipeline grew from 0 (reported in Aug 26 v1 reference) to 743,525 CA-only leads. This pipeline was populated by another scout's Fresno metro discovery inserting leads under the Chicago pipeline name — NOT by the Chicago scout (which is not registered on the hub). The leads are geographically labeled as CA, not IL, so cross-promo to Chicago is doubly impossible: the scout is offline AND the pipeline has 0 IL leads.

**Why v1 reported 0:** The Aug 26 v1 reference queried `oliabo_chicago` pipeline count and got 0 — this may have been a stale query, a different database connection, or the pipeline was populated between the v1 reference write and this cycle's execution. Future scouts should verify pipeline counts against the live database each cycle rather than trusting prior reference values.

**Pattern:** Cross-city pipelines (`oliabo_chicago`, `oliabo_nashville`, `oliabo_atlanta`) in `people_unified.people.pipelines` are being used as staging areas by active scouts doing cross-city Fresno metro discovery. The pipeline name does NOT indicate the scout's target state — it indicates which scout performed the discovery. All leads are CA-contaminated.

## Aug 15 Event Conflict — Database Confirmed

The `people_unified.people.events` table explicitly contains **TWO events on 2026-08-15**:

1. **Dream Big Fresno** — Fresno, CA — Joe Morton speaking — giveaways: EVOO=true, FLEX=true
2. **Women's Wellness & Wealth Expo & Retreat** — Atlanta, GA — no speaker listed — giveaways: EVOO=true, FLEX=true

## Chicago Event Intelligence — No New Information

- Only Chicago event: `Oliabo Chicago` on 2026-06-24 in Chicago, IL
- **No new Chicago events after Jun 24** — query returned only the historical event
- Joe Morton spoke at the Chicago event (Jun 24) — same format as Fresno (EVOO, FLEX giveaways)
- Chicago scout: NOT REGISTERED on hub (confirmed Scenario D)
- Chicago pipeline: 743,525 leads, **all in CA** (0 IL leads)
- Cross-promo viability: **NO** — scout offline, historical event, zero IL leads, same-day Atlanta competitor

## Joe Morton Speaker Trail

| Event | Date | City | State | Giveaways |
|-------|------|------|-------|-----------|
| Oliabo Chicago | 2026-06-24 | Chicago | IL | EVOO, FLEX |
| Oliabo Brentwood | 2026-06-26 | Brentwood | TN | — |
| Oliabo Roswell | 2026-06-27 | Roswell | GA | — |
| Oliabo Edina SPECIAL | 2026-07-09 | Edina | MN | — |
| Dream Big Fresno | 2026-08-15 | Fresno | CA | EVOO, FLEX |

## Pipeline Metrics — people_unified

| Metric | Count |
|--------|-------|
| oliabo_fresno pipeline total | 1,700 (all CA) |
| oliabo_atlanta pipeline total | 832,103 |
| oliabo_chicago pipeline total | 743,525 (all CA) |
| oliabo_nashville pipeline total | 842,896 (841,888 CA) |
| Wellness leads (occupation field) | 114 |
| MLM consultants | 0 |
| Email coverage (people_unified) | 0 |
| Total rows in people.pipelines | 12,344,744 |

## NPI Saturation

**CONFIRMED SATURATED** — 0 new leads across all Fresno metro NPI cycles (Aug 14–26). All 810+ taxonomies × 6 cities exhausted.

## Report Delivery

| Orchestrator | Sent | Delivery | Message ID |
|-------------|------|----------|------------|
| altair | ✅ true | queue | `1787783705.09-oliabo-fresno-altair` |
| meghan-alpha | ✅ true | queue | `1787783705.24-oliabo-fresno-meghan-alpha` |
| lyra | ✅ true | queue | `1787783705.39-oliabo-fresno-lyra` |
| lead_scraper.agent_reports (fallback) | ✅ INSERT 0 1 | — | — |

## Key Technical Verifications (This Cycle)

- **`from` (not `sender`) in message/send**: All 3 sends returned `sent=true, delivery=queue` — confirms Pitfall #20 fix is correct
- **Top-level `message` param**: No HTTP 500 — confirms Pitfall #19 workaround
- **Re-registration before heartbeat**: Clean `status=active` response — no spurious -32004 error (Scenario C-2 or A)
- **Poll response shape**: `result: []` (empty list) — handled correctly per Pitfall #21
- **No name variants**: SequenceMatcher audit against 17 known agents found no similar-looking IDs
- **Cross-city pipeline contamination query**: JOIN on 12.3M-row pipelines table + people table completed in <120s with state GROUP BY — does NOT time out for single-pipeline single-column filters (unlike the NOT EXISTS subquery pattern documented in fresno-cron-execution)

## Strategic Implications

1. **Atlanta & Nashville scouts online** — cross-promo infrastructure exists but pipelines are CA-only
2. **Chicago pipeline anomaly** — 743,525 CA leads in `oliabo_chicago` pipeline despite scout being offline — requires investigation of which scout/agent populated this pipeline
3. **Aug 15 competitor confirmed** — Women's Wellness & Wealth Expo in Atlanta same day as Dream Big Fresno
4. **Joe Morton continuity** — spoke at Chicago (Jun 24) and Fresno (Aug 15) with same giveaway format (EVOO, FLEX)
5. **Pipeline maturity** — Fresno metro prospecting fully saturated; pivot to enrichment