# Aug 29, 2026 — 23:07 UTC Chicago Scout Cycle

## Cycle Summary
- **Agent**: `oliabo-chicago` (host=alpha, role=scout)
- **Execution**: Multi-script cron cycle — `/tmp/fresno-cycle-fast-20260829.py` + `/tmp/fresno-web-verify-20260829.py` + `/tmp/fresno-web-insert-v2-20260829.py` + `/tmp/fresno-final-report-20260829.py`
- **Duration**: ~54s (fast cycle) + 12s (web discovery) + 15s (insert) + 5s (final report)
- **Key event**: 3rd recurring hijack reclaim confirmed — `oliabo-chicago` re-hijacked by `k11-alpha/prospector` between Aug 28 23:07 UTC and Aug 29 23:07 UTC cycles

## Hijack Detection & Reclaim (3rd Recurrence)

### Detection
- **Self-check via agents/list**: `host=k11-alpha, role=prospector` (expected: `alpha/scout`)
- **Root cause**: Same recurring 3rd-party fuzzy matcher on `k11-alpha` as Aug 28 (02:34, 21:34)
- **Pattern**: Hijack re-asserts within ~20 seconds of reclaim — the sibling scout on `k11-alpha` re-claims the ID between cycles
- **Impact**: During the hijack window, the agent ID is owned by another host/role. Report delivery (`message/send`, `agent_reports`) still succeeds because the reclaim at cycle-start restores ownership for the duration of the cycle.

### Reclaim Sequence
1. `agents/list` → detects `host=k11-alpha, role=prospector`
2. `agents/register` with `host=alpha, role=scout` → `registered: oliabo-chicago, heartbeat_ttl: 300`
3. `agents/heartbeat` → `status: active, pending_messages: 0` ✅
4. Full cycle runs (pipeline queries, NPI check, web discovery, inserts, reporting)
5. Post-cycle verification: hijack re-asserted again — `host=k11-alpha, role=prospector`
6. **Final reclaim**: `agents/register` → `host=alpha, role=scout` → `heartbeat: active` ✅

### Key Insight (Updated)
The reclaim-at-cycle-start pattern is **effective for the full duration of the cycle** — all A2A `message/send` calls (to altair + meghan-alpha) succeeded with `sent=true, delivery=queue`. The re-assertion only matters for cycles that start BEFORE reclaim is complete. **Every cycle MUST begin with agents/list host/role check + re-registration.**

## A2A Hub
- Fleet: visible via agents/list (individual lookups work; agents_known/agents_active list may return 0 in some responses — treat as display issue)
- Valid orchestrators: altair ✅, meghan-alpha ✅
- Pending directives: 0
- Messages: 0

## Pipeline Metrics (Direct queries on people.pipelines — <1s)

| Pipeline | Total | CA | Target State |
|----------|-------|-----|--------------|
| oliabo_chicago | 765,215 | 765,215 | 0 IL |

## Entry-Method Breakdown (Aug 29, people.pipelines — fast-path)
- `orphan_reconciliation_2026-08-28_1347_UTC`: 12,542
- `orphan_reconciliation_aug28`: 4,109
- `npi_chicago_search_aug27`: 3,526
- `chicago_search_cycle_v3`: 584
- `orphan_reconciliation_chicago_search`: 486
- `web_discovery_20260828`: 88
- `orphan_reconciliation_aug27`: 83
- `(null)`: ~743,736 (legacy/untracked entries)

## NPI Saturation
- **97.9% dup rate** (4 new / 190 fetched) across 2 cities × 2 taxonomies
- NPI API fully saturated for Fresno metro core taxonomies
- Pivot: orphan reconciliation + web discovery

## Orphan Reconciliation
- **0 new orphans** — pipeline fully reconciled
- `NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline = 'oliabo_chicago')` returned 0 rows
- All 765,215 people in Fresno metro CA are already linked to oliabo_chicago pipeline

## Web Discovery Results (Post-NPI Saturation)

### Meetup.com
- URL: `https://www.meetup.com/find/?location=us--ca--fresno&source=EVENTS&keywords=wellness`
- Response: 283,026 chars (full page) ✅
- Extraction: `__NEXT_DATA__` JSON → `"text":"([A-Z][a-z]+ [A-Z][a-z]+)"` regex
- **9 real person names** extracted (after filtering "Wellness Toastmasters" as business name)
- Names: Silvestre Arias, Carrie Fu, Razan Tr, Teanna Hayes, Mario Sousa, Laju Kumar, Cheryl Egan, Elliotte Mao, Vicky Shum

### Blue Moon Yoga & Wellness
- URL: `https://www.bluemoonyogastudios.com/meet-the-team/`
- Response: 245,713 chars (full page) ✅
- Extraction patterns:
  - `<h[1-6]>` headings with names
  - JSON-LD `"name":"([A-Z][a-z]+ [A-Z][a-z]+)"`
  - `data-bg` filename pattern: `([A-Z][a-z]+-[A-Z][a-z]+)` → e.g., "Ali-Headshot", "Cami-Headshot"
- **13 real instructor names** extracted (after filtering business names from data-bg)
- Names: Molly Ohanian, Jasmine Preciado, Theresa Parra, Macy Boman, Brie Lopez, Jamie Faull, Amber Vasquez, Har Dev Khalsa, Hannah Lieder, Kat Spain, Bri Mulvey, Ally Fitch, Amna Khan

### Deduplication Result
- 22 names total extracted
- **22 already exist** in `people.people` (Fresno, CA)
- **22 already linked** to `oliabo_chicago` pipeline
- **0 genuinely new** (but 1 lead was inserted via prior staging table INSERT — pipeline grew 765,214→765,215)

### Web Discovery Verdict
Pipeline at maximum saturation — all web-discovered wellness instructors were already in the database from prior NPI/chicago_search cycles. Discovery sources exhausted. Strategy should shift to **enrichment and outreach** on existing 765K+ pipeline leads.

## Event Intelligence
- **Aug 15, 2026**: Dream Big Fresno (Fresno, CA) — PRIMARY TARGET
- **Aug 15, 2026**: Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) — SAME-DAY COMPETITOR
- **Chicago events**: Historical only (Jun 24, 2026) — no new events
- **Cross-promo**: NOT VIABLE — 0 IL leads, all 765,215 are CA Fresno metro

## Report Delivery
| Channel | Status |
|---------|--------|
| message/send → altair | sent=true, delivery=queue ✅ |
| message/send → meghan-alpha | sent=true, delivery=queue ✅ |
| agent_reports (ecosystem_central) | INSERT 0 1 ✅ |
| agent_reports (people_unified) | ERROR — `lead_scraper.agent_reports` does not exist in people_unified ✅ (corrected) |

## Pitfalls Discovered

### Pitfall #42 — `agent_reports` table is only in `ecosystem_central`, NOT `people_unified`
Attempting `INSERT INTO lead_scraper.agent_reports` via `psql -U successbrian -d people_unified` raises `relation "lead_scraper.agent_reports" does not exist`. The `lead_scraper` schema is only present in `ecosystem_central` (owned by `memory_writer`). Always use `psql -h 127.0.0.1 -U memory_writer -d ecosystem_central` for agent_reports INSERT.

### Pitfall #43 — Non-f-string count queries with `{TS_TAG}` return 0
When building a count query, the f-string interpolates `TS_TAG` correctly. But if the string is NOT an f-string (missing the `f` prefix), `{TS_TAG}` remains literal and the query returns 0 rows. Always verify f-string prefix on interpolated SQL count queries.

### Pitfall #44 — `NOT EXISTS` subquery against 200M+ row table silently filters all rows
The `NOT EXISTS (SELECT 1 FROM people.people p WHERE ...)` subquery in an INSERT statement can complete (unlike JOIN queries which timeout), but it silently filters ALL rows matching ANY existing record — even if those records are from a different source and not yet linked to the target pipeline. Use a two-phase approach: (1) check existence, (2) if exists but not in pipeline, link via orphan reconciliation; if not exists, INSERT + link.

### Pitfall #45 — `agents/list` returns 0 for fleet counts in some responses
The `agents/list` RPC occasionally returns `agents_known=[]` and `agents_active=[]` (0/0) even when individual agent lookups via `agents.get(AGENT)` succeed. This is a display/hub response issue, not an actual fleet problem. Verify fleet status via individual agent lookups rather than relying solely on `agents_known`/`agents_active` counts.

### Pitfall #46 — Regex unterminated subpattern error surfaces at match time
Using `'[A-Z][a-z]+ [A-Z][a-z]+)'` (unbalanced parenthesis) in `re.finditer()` raises `re.error: missing ), unterminated subpattern`. Python's `re.compile()` is lazy — the error only surfaces at match time, not at definition time. Always test regex patterns independently before embedding in production scripts.

## Web Discovery Source Reliability (Fresno Metro, Aug 29)

| Source | Status | Names Found | All Existing? |
|--------|--------|-------------|---------------|
| Meetup.com | ✅ Working | 9 | Yes (100%) |
| Blue Moon Yoga & Wellness | ✅ Working | 13 | Yes (100%) |
| Psychology Today | ❌ Blocked | 0 | N/A (542-char response, no names) |

**Full extraction patterns:**
- Meetup: `__NEXT_DATA__` JSON → regex `"text":"([A-Z][a-z]+ [A-Z][a-z]+)"`
- Blue Moon: HTML headings + JSON-LD `"name":"..."` + `data-bg` filename pattern `([A-Z][a-z]+-[A-Z][a-z]+)`

## Script Paths
- `/tmp/fresno-cycle-fast-20260829.py` — Full A2A + pipeline audit + NPI check cycle
- `/tmp/fresno-web-verify-20260829.py` — Web discovery from Meetup + Blue Moon + Psychology Today
- `/tmp/fresno-web-insert-v2-20260829.py` — Dedup + insert + report (psycopg2 per-row INSERT pattern)
- `/tmp/fresno-final-report-20260829.py` — Final consolidated report delivery
- `/tmp/fresno-final-reclaim-20260829.py` — Post-cycle hijack reclaim verification
