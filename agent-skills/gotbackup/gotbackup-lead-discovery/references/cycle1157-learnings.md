# Got Backup Heartbeat Cycle #1157 Learnings (2026-09-04)

## Cycle Results
- **10 new leads added** (3 real estate + 3 pastors + 3 nurses from npi_atlanta + 1 nurse from npi_clovis)
- **212 total leads** in leads-found.md (was 202)
- Verification PASSED — 212 unique IDs, 0 duplicates, header/footer counts consistent

## Source Yields (PER_SOURCE_CAP=3, LEAD_CAP=10)

| Source | Raw Found | Accepted | Notes |
|--------|-----------|----------|-------|
| cslb_contractors | 30 | 0 | All bad emails (free providers + junk domains) |
| npi_visalia | 29 | 0 | Exhausted — all remaining emails are free providers |
| fastexpert_realtor | 30 | 3 | 14 dup-email rejections caught; 3 business-domain emails accepted |
| npi_fresno_metro | 1 | 0 | Only 1 row found, bad email |
| six_state_scraper | 30 | 3 | 3 pastors with professional domain emails |
| npi_atlanta | 30 | 3 | Nurses extracted from `extra_data->>'notes'` field via `lower(notes) LIKE '%nurse%'` |
| npi_clovis | 30 | 1 | 29 filtered; LEAD_CAP hit at this source (9 already collected) |

## Key Learnings

### 1. PER_SOURCE_CAP is now 3 (not 5)
Original value was 5 (cycle 1152). Reduced to 3 as of Cycle #1155 to widen profession spread as sources exhaust. The SKILL.md DIVERSIFICATION PATTERN section still says PER_SOURCE_CAP=5 — needs correction.

### 2. Consolidated find+apply is the production pattern (NOT append_leads.py)
Since ~Cycle #1127, production uses `cycle{N}_find_apply.py` — a single script that queries `people_unified.people.people` directly, filters inline, and appends with verification. The `leads_*.json` files are vestigial. The SKILL.md CURRENT PRODUCTION PATTERN section still references `append_leads.py` reading `leads_*.json` — needs correction.

### 3. cslb_contractors degraded
21,994+ rows available but 0 of 30 passed email quality filters. Most are free-provider or junk-domain emails. Source needs query reevaluation.

### 4. npi_visalia exhausted
Confirmed: 0 yield for 2 consecutive cycles (1156, 1157). Source naturally falls through in SOURCES list — no reordering needed.

### 5. npi_atlanta notes extraction pattern
For sources where `occupation` is NULL, use `extra_data->>'notes'` with `lower() LIKE '%nurse%'` to classify. Applied via SOURCES tuple: `('npi_atlanta', "AND lower(extra_data->>'notes') LIKE '%nurse%'")`.

### 6. Email dedup is robust
The `file_emails` set (all emails already in leads-found.md, normalized lowercase) correctly catches duplicates across sources. 14 fastexpert_realtor rejections this cycle alone.

## Script Patching (Cycle bump)
- `cycle1157_find_apply.py` was created from `cycle1156_find_apply.py` — script is fully parameterized by CYCLE_NUM, no content changes needed beyond the number.
- `scripts/bump_cycle.py` (introduced Cycle #1155) automates the bump.
