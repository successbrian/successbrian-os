# Cycle #227 — FL Cities + Cross-State Dry Confirmation

**Date:** 2026-08-11
**Deployment:** 5 leads (#2297-#2301), all FL Real Estate NEW CITIES
**Total leads after:** 692 (672 six-pipe entries)

## Key Findings

### 1. FL Real Estate — 5 New Cities
Deployed: Alligator Point, Ave Maria, Avon Park, Bal Harbour, Bay Harbor Islands.
All 5 from `people_unified.public.lead` table. Zero contact info — enrichment pending.
FL cities: 116 of 679+ (17.1% penetration). Enrichment backlog: 126 leads.

### 2. Oliabo Cross-State — NEAR-DEAD
Query: `SELECT location_state, COUNT(*) FROM oliabo_leads WHERE email IS NOT NULL GROUP BY location_state`
Result: MN=13, NE=2, SD=1, IA=1. WI, IL = ZERO.
Cross-state expansion is NOT viable. The "3+ million rows" claim is misleading — the table's ID range goes to 3M+ but rows with usable emails are concentrated in MN (~20 total).

### 3. Church Contacts — Source Clarification
The cpcedina.org, mtolivet.org, friendshipmn.org emails deployed in previous cycles are NOT from oliabo_leads. They were scraped from church staff directory web pages using browser navigation. The `oliabo_leads` table has zero church-related data (confirmed: notes/search_keywords IS NULL for all church-related terms).

### 4. Schema Correction
The `oliabo_leads` table uses `location_state` NOT `state` as the column name.
Correct query: `SELECT ... location_state FROM oliabo_leads WHERE location_state IN (...)`

### 5. FL City Cross-Reference Technique
The grep-based cross-reference for FL cities must account for:
- City names appearing in cycle summaries and strategy mentions (not just deployed entries)
- City names appearing inside other entry's descriptions (e.g., "Bay Harbor Islands" appears in the "Bal Harbour" entry description)
- Use `grep -c "^||||||.*City Name"` to count only actual deployed entries (6-pipe lines)

## Pipeline Status Post-#227

| Pipeline | Status | Count |
|----------|--------|-------|
| FL Real Estate | ACTIVE | 126 leads, 116 cities, 17.1% |
| Church Staff | HELD (browser-only) | 19 deployed, 13+ untapped |
| Psychology Today | EXHAUSTED | ~475 deployed, all pages scraped |
| Oliabo MN Wellness | EXHAUSTED | All 20 MN deployed |
| Oliabo Cross-State | NEAR-DEAD | 4 out-of-state leads total |
| Enrichment Backlog | CRITICAL | 126 FL leads with zero contact info |

## Strategy #228
n8n enrichment pipeline BUILD (CRITICAL — 126 leads waiting, 16 cycles mentioned, zero progress), church vertical continuation via browser, 3-5 new FL cities, competitive intel sweep.
