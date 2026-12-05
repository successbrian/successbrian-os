# Oliabo Nashville Scout Execution — July 20, 2026

## Cycle Purpose
Run as scheduled cron to discover Fresno metro prospects for Dream Big Fresno (Aug 15, 2026).

## Database Inserts Performed

### people_unified.people (oliabo_nashville pipeline)
- Inserted 20 Fresno physicians via NPI Registry API
- Inserted 15 nutritionists via NPI Registry API
- Linked all to `oliabo_nashville` pipeline with status='suspect'

## Metrics Captured

| Database | Metric | Value |
|----------|--------|-------|
| people_unified | oliabo_nashville leads | 764 (pre: 735) |
| people_unified | CA-only wellness leads | 463 |
| people_unified | Out-of-state contamination | 0 |
| ecosystem_central | Fresno metro total leads | 10,956 |
| ecosystem_central | Chiropractors | 803 |
| ecosystem_central | Massage therapists | 106 |
| ecosystem_central | Nutritionists | 60 |
| ecosystem_central | Physicians | 2,171 |
| ecosystem_central | Leads with emails | 4 |

## Cross-Promo Threshold Verification

**Atlanta Scout Check:**
- Hub status: offline (expired heartbeat)
- GA contamination in Fresno: 0 wellness/MLM leads
- Threshold: ≥10 wellness/MLM leads required for viability
- Result: NOT VIABLE — No GA leads for cross-promo

**Nashville Scout Check:**
- Hub status: Active (k11-alpha, city-scout)
- Pipeline: 735 leads (all CA-based, no TN/GA leads exist)
- Aug 15 Event: None scheduled
- No cross-promo conflict risk

## Key Findings

1. **NPI Registry remains primary high-yield source** — 9,746 providers via `npi_fresno_metro` source
2. **Email coverage critically low** — Only 4 verified emails across 10,956+ leads
3. **Chiropractors are prime target demographic** — 803 in ecosystem_central, known MLM crossover
4. **No contamination detected in oliabo_nashville pipeline** — All 764 leads are CA-based

## Action Items

- [ ] Enrich 463 wellness leads via Meghan's people-scout pipeline for emails
- [ ] Phone outreach viable for 501 leads with phone numbers
- [ ] Consider targeted search for fitness studios, gyms, yoga instructors in Fresno metro