# Aug 27, 2026 Fresno Scout Cycle Execution — Verified

Autonomous A2A cycle for `oliabo-fresno` executed in cron mode via file-based script pattern.

## Cycle Date
Wednesday, August 27, 2026 — 02:34 UTC

## A2A Hub Status (Live)

| Field | Value |
|-------|-------|
| HUB | http://100.118.196.66:18087 (root path) |
| oliabo-fresno | Registered, active, host=alpha, role=scout, heartbeat_ttl=300 |
| Fleet | 17 known, 17 active |
| Hub uptime | 685,816 seconds (~7.9 days) |
| Pending messages (hub) | 4 |
| Pending directives (oliabo-fresno) | 0 |

## Registration & Heartbeat

- **Re-registration**: Clean — `registered: oliabo-fresno`, heartbeat_ttl=300 (Scenario D guard)
- **Heartbeat**: Clean `status: active` — NO spurious -32004 error (registration was stable, agent within TTL window)
- **agents/list**: host=alpha, role=scout, status=active, last_heartbeat=current

## Poll Results

- Raw poll result: `{\"result\": []}` — empty list shape handled correctly
- Total messages: 0 | Meaningful: 0 | Empty broadcasts filtered: 0
- No pending directives for oliabo-fresno

## Pipeline Metrics (Live)

| Pipeline | Total | State Breakdown | Target-State Leads |
|----------|-------|-----------------|---------------------|
| oliabo_fresno | 1,702 | 1,702 CA | 0 OOS |
| oliabo_atlanta | 832,103 | 832,074 CA / 19 GA / 10 null | 19 GA |
| oliabo_chicago | 743,526 | 743,526 CA | **0 IL** |
| oliabo_nashville | 837,545 | 837,512 CA / 33 null | **0 TN** |

**Performance note**: `people.pipelines` has `state`/`city` columns directly. State breakdowns complete in <1s without JOINing the 200M+ row `people.people` table. The JOIN approach was killed by the server at 74s.

**Query Performance Observations (Aug 27, 2026):**
- Wellness/MLM queries on `people.people` table (200M+ rows) timed out after 30 seconds - expected for text-pattern searches on large tables
- Email coverage query for oliabo_fresno pipeline returned 0 - consistent with historical data showing institutional emails, phone numbers stored in email field, and DuckDuckGo error addresses
- Direct pipelines queries (no JOIN) remain the reliable fast path for state breakdowns and pipeline totals

## Chicago Event Intel

| Check | Result |
|-------|--------|
| oliabo-chicago on hub | NOT REGISTERED (Scenario D: purged, absent from agents_known) |
| Chicago events in DB | Only: Oliabo Chicago — 2026-06-24 — Chicago, IL — Joe Morton |
| New Chicago events after Jun 24 | NONE |
| Chicago pipeline IL leads | 0 (all 743,526 are CA) |
| Cross-promo viability | NO — scout offline, historical event, 0 IL leads |

## Aug 15 Event Conflict (DB-Confirmed)

Two events in `people_unified.people.events` on 2026-08-15:
1. Dream Big Fresno — Fresno, CA — Joe Morton — has_evoo=t, has_flex=t
2. Womens Wellness and Wealth Expo and Retreat — Atlanta, GA — (no speaker) — has_evoo=t, has_flex=t

## Report Delivery

| Channel | Status |
|---------|--------|
| message/send -> altair | sent=true, delivery=queue |
| message/send -> meghan-alpha | sent=true, delivery=queue |
| agent_reports INSERT | INSERT 0 1 (via memory_writer + PGPASSFILE) |

## Technical Verifications

- `from` (not `sender`), top-level `message` param — all sends OK
- Poll shape `result: []` (list) handled correctly
- Clean heartbeat (no spurious -32004) — registration was stable
- agent_reports requires memory_writer role (successbrian = permission denied)
- JSON apostrophe escaping needed for agent_reports INSERT
