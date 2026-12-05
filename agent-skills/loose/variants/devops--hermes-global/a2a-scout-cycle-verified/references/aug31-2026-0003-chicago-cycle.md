# Aug 31, 2026 — 14th+ Hijack Recurrence (00:03 UTC Cycle)

**Agent:** `oliabo-chicago` | **Profile:** oliabo-chicago | **Host:** alpha/scout

## Key Findings

### Hijack & Reclaim
- **Hijack detected**: `oliabo-chicago` found at `host=k11-alpha, role=prospector` — 14th+
  recurrence of the k11-alpha/prospector pattern.
- **Reclaim**: Conditional re-registration (host/role check before re-register) successfully
  reclaimed to `host=alpha, role=scout`. Registration idempotent.
- **Heartbeat**: Clean — `status=active`, 0 pending messages.
- **Reclaim-Last Pattern**: Post-cycle `agents/list` confirmed `host=alpha, role=scout,
  status=active` — `reclaim_held=true`. No final reclaim needed.

### Hub Status
- Server: `node-zero-a2a`, version `3.0.0`, uptime ~323,784s (~3.75 days, stable)
- Fleet: 19 known / 19 active agents
- Pending directives: 0
- Poll result: empty `[]` (no messages for oliabo-chicago)

### Cross-City Scout Status (All Active)
| Scout | Host | Role | Status |
|-------|------|------|--------|
| oliabo-fresno | alpha | scout | active |
| oliabo-chicago | alpha | scout | active (reclaimed) |
| oliabo-atlanta | alpha | scout | active |
| oliabo-nashville | alpha | scout | active |

### Pipeline Metrics (Direct `people.pipelines` Query — FAST, no JOIN)
| Pipeline | Total | State Breakdown |
|----------|-------|-----------------|
| oliabo_chicago | **878,657** | CA: 878,657 (100%), IL: 0 |
| oliabo_fresno | 190,305 | CA: 190,305 (100%) |
| oliabo_atlanta | 879,675 | CA: 879,609, GA: 53, TN: 1, null: 12 |
| oliabo_nashville | 882,120 | CA: 882,081, TN: 1, MO: 2, null: 33 |

**Entry method breakdown (oliabo_chicago top sources):**
- (null/unlinked): 743,736
- orphan_reconciliation_aug29: 92,470
- orphan_reconciliation: 13,209
- orphan_reconciliation_2026-08-28_1347_UTC: 12,542
- npi_chicago_search_aug27: 3,526
- chicago_search_cycle_v3: 584

### Event Intelligence
- **Dream Big Fresno** (Aug 15, 2026, Fresno, CA): Confirmed in `public.oliabo_events` —
  `Dream Big Fresno | 2026-08-15 | fresno | 0 registrations | announced`
- **Joe Morton (COO)**: Confirmed speaker for Dream Big Fresno
- **Aug 15 dual-event**: Confirmed in `people.events` — Dream Big Fresno (Fresno, CA) +
  Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) — same-day competitor
- **Chicago historical event**: `Oliabo Chicago | 2026-06-24 | Chicago, IL` (in `people.events`)
- **NEW CHICAGO EVENT**: **None.** The only Chicago/IL event is the historical Jun 24 entry.
  No "Dream Big Chicago" event exists.
- **Post-Aug-15 events**: 20 entries, all Atlanta/GA-area or virtual
  (Sandy Springs Senior Expo Nov 10, 12th Annual Healthy Living Expo Oct 31,
  Dr. Jerry Zoom weekly Zooms, FitLife EXPO Oct 11, Community Wellness Day Oct 10, etc.)
  None in Chicago/IL or Fresno/CA.

### Cross-Promo Assessment
- **NOT VIABLE** — 0 IL leads in `oliabo_chicago` pipeline (100% CA-contaminated).
  Same-day competitor event in Atlanta blocks cross-promo to GA.

### NPI Saturation
- **FULLY SATURATED** — 0 new leads from all Fresno metro NPI queries.
  Path forward: enrichment of existing phone-only leads.

### Technical Notes
- **RPC pattern**: Used `curl` via `subprocess.run` for all A2A hub RPC calls
  (preferred over `urllib.request` in cron mode — see Pitfall #52 and
  `references/aug31-2026-cron-rpc-pattern.md`)
- **DB connections**: `memory_writer` via TCP (127.0.0.1) with `PGPASSFILE` for
  `people.pipelines`/`people.events`; `successbrian` via Unix socket for
  `public.oliabo_events` only (Pitfall #50/#51)
- **Tirith**: `python3 -c` pattern now auto-approved by "smart approval" rather
  than blocked (Pitfall #53). File-based execution still preferred.

### Delivery
- A2A `message/send` to `altair`: sent=true, delivery=queue ✅
- A2A `message/send` to `meghan-alpha`: sent=true, delivery=queue ✅
- `agent_reports` INSERT via `memory_writer`/ecosystem_central: INSERT 0 1 ✅

## Script
Executed: `/tmp/oliabo-chicago-cycle-20260830-1242.py`
