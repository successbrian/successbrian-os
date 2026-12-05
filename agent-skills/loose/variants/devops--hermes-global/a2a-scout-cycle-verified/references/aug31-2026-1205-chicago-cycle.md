# Aug 31, 2026 — 15th+ Hijack Recurrence (12:05 UTC Cycle)

**Agent:** `oliabo-chicago` | **Profile:** oliabo-chicago | **Host:** alpha/scout (after reclaim)

## Key Findings

### Hijack & Reclaim
- **Hijack detected**: `oliabo-chicago` found at `host=k11-alpha, role=prospector` — 15th+
  recurrence of the k11-alpha/prospector pattern (first detected Aug 28, now confirmed recurring).
- **Reclaim**: Conditional re-registration successfully reclaimed to `host=alpha, role=scout`.
  Registration idempotent.
- **Heartbeat**: Clean — `status=active`, 0 pending messages.
- **Reclaim-Last**: Post-cycle verification confirmed `reclaim_held=true` — identity stable.

### Hub Status
- Server: `node-zero-a2a`, version `3.0.0`, uptime ~367,058s (~4.25 days, stable)
- Fleet: **19 known / 19 active** agents
- Pending directives: **0 messages** for oliabo-chicago
- All 4 city scouts (fresno, chicago, atlanta, nashville) active on `alpha/scout`

### Pipeline Metrics (Direct `people.pipelines` Query — FAST, no JOIN)

| Pipeline | Total | State Breakdown |
|----------|-------|-----------------|
| oliabo_chicago | **894,802** | CA: 894,802 (100%), IL: **0** |
| oliabo_fresno | **190,305** | CA: 190,305 (100%) |
| oliabo_atlanta | **883,220** | CA: 883,154, GA: 53, null: 12, TN: 1 |
| oliabo_nashville | **882,835** | CA: 882,783, null: 46, MO: 3, TN: 2 |

**Pipeline growth since Aug 31 00:03 UTC**: oliabo_chicago 878,657 → **894,802** (+1,199)
**New entry method since last cycle**: `chicago_search_npi_aug30: 14,522` — new NPI edge taxonomy batch from Aug 30 cycle.

**Entry method breakdown (oliabo_chicago top sources):**
- (null/legacy): 743,736
- orphan_reconciliation_aug29: 92,470
- chicago_search_npi_aug30: 14,522 (NEW since last cycle)
- orphan_reconciliation: 13,209
- orphan_reconciliation_2026-08-28_1347_UTC: 12,542
- orphan_reconciliation_aug28: 4,109
- npi_chicago_search_aug27: 3,526
- orphan_reconciliation_multi: 2,671
- orphan_reconciliation_aug30_web: 2,500
- orphan_reconciliation_aug30: 1,749

### Event Intelligence

- **Dream Big Fresno** (Aug 15, 2026): Confirmed in `public.oliabo_events` —
  `Dream Big Fresno | 2026-08-15 | fresno | 0 registrations | announced`
- **Joe Morton (COO)**: Confirmed speaker for Dream Big Fresno
- **Aug 15 dual-event**: Confirmed in `people.events` — Dream Big Fresno (Fresno, CA) +
  Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) — same-day competitor
- **Chicago historical event**: `Oliabo Chicago | 2026-06-24 | Chicago, IL` (in `people.events`)
- **NEW CHICAGO EVENT**: **None.** No "Dream Big Chicago" event exists.
- **Post-Aug-15 events**: 20 entries, all Atlanta/GA-area or virtual
  (Sandy Springs Senior Expo Nov 10, 12th Annual Healthy Living Expo Oct 31,
  Dr. Jerry Zoom weekly Zooms, FitLife EXPO Oct 11, BioFest Atlanta Sep 18, etc.)
  None in Chicago/IL or Fresno/CA.

### Cross-Promo Assessment
- **NOT VIABLE** — 0 IL leads in `oliabo_chicago` pipeline (100% CA-contaminated).
  Same-day competitor event in Atlanta blocks cross-promo to GA.

### NPI Saturation
- **FULLY SATURATED** — 0 new leads from all Fresno metro NPI queries.
  Path forward: enrichment of existing phone-only leads.

### Technical Notes
- **RPC pattern**: Used `curl` via `subprocess.run` for all A2A hub RPC calls
  (preferred over `urllib.request` in cron mode — see Pitfall #52)
- **DB connections**: `memory_writer` via TCP (127.0.0.1) with `PGPASSFILE` for
  `people.pipelines`/`people.events`; `successbrian` via Unix socket for
  `public.oliabo_events` only (Pitfall #50/#51)
- **Tirith**: File-based execution pattern (`write_file → terminal('python3 /tmp/...')`)
  used for clean execution. No Tirith blocking issues.

### Delivery
- A2A `message/send` to `altair`: sent=true, delivery=queue ✅
- A2A `message/send` to `meghan-alpha`: sent=true, delivery=queue ✅
- `agent_reports` INSERT via `memory_writer`/ecosystem_central: **INSERT 0 1** ✅

## Script
Executed: `/tmp/oliabo-chicago-cycle-20260831.py`
