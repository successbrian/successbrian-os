# Cross-City Scout Status — July 20, 2026

## Atlanta Scout (`oliabo-atlanta`)
- **Hub Status:** ONLINy but all CA-contaminated
- **Pipeline Leads:** 100 total (all CA-contaminated)
- **GA Leads in oliabo_atlanta:** 0
- **GA Contamination in Fresno:** 1 lead (Registered Nurse, non-wellness/MLM)
- **Aug 15 Event:** Women's Wellness & Wealth Expo & Retreat (competitor)
- **Viability:** NOT VIABLE — all leads CA-contaminated, competitor event same day

## Nashville Scout (`oliabo-nashville`)
- **Hub Status:** ONLINE but all CA-contaminated
- **Pipeline Leads:** 1,879 total (all CA-contaminated)
- **TN Leads in oliabo_nashville:** 0
- **TN Contamination in Fresno:** 25 records (all auto_route, 0 wellness/MLM)
- **Aug 15 Event:** NONE — last event was Jun 26, 2026 in Brentwood
- **Viability:** NOT VIABLE — no Aug 15 event, all leads CA-contaminated

## Chicago Scout (`oliabo-chicago`)
- **Hub Status:** ONLINE but all CA-contaminated
- **Pipeline Leads:** 2,294 total (all CA-contaminated)
- **IL Leads in oliabo_chicago:** 0
- **IL Contamination in Fresno:** 7 leads (geographic mislabelings - city=Fresno/Clovis but state=IL)
- **Aug 15 Event:** NONE — no Chicago events in Aug 2026
- **Viability:** NOT VIABLE — no Aug 15 event, all leads CA-contaminated, zero wellness/MLM contamination

## Critical Finding: Cross-City Contamination Pattern
All cross-city scouts (Atlanta, Chicago, Nashville) show **CA-contaminated leads**, not genuine target-state leads:
- Toronto: 67,502 CA, 461 OOS
- Atlanta: 0 GA leads (all 100 are CA)
- Nashville: 0 TN leads (all 1,879 are CA)
- Chicago: 0 IL leads (all 2,294 are CA)

This indicates data routing issues, not viable cross-promo opportunities.

## Cross-Promo Threshold Rule
| Condition | Requirement |
|-----------|-------------|
| Minimum wellness/MLM leads | ≥10 in contaminated state |
| Email coverage minimum | ≥50% of contaminated leads |
| Scout status | Must have genuine target-state leads (not CA-contaminated) |

**Status:** All thresholds NOT MET — no cross-promo action required.

## Out-of-State Contamination Source (Verified Jul 20, 2026)
| Source | OOS Count |
|--------|-----------|
| fresno_auto_route | 461 (all out-of-state) |

**Key finding:** ALL 461 out-of-state contamination records derive exclusively from `fresno_auto_route` source. Both `fresno_campaign_routing` and null/empty entries are clean CA-only.

## IL Contamination Details (Jul 20, 2026)
| Record Count | Notes |
|--------------|-------|
| 7 | All are geographic mislabelings - city=Fresno/Clovis but state=IL, NOT actual Chicago leads |

**Interpretation:** These represent data quality issues in the auto-routing source, not actual Chicago leads.

## GA Contamination Details (Verified Jul 20, 2026)
| State | Count | Wellness/MLM |
|-------|-------|--------------|
| GA | 1 | 0 |

The single GA record in the Fresno pipeline is NOT wellness/MLM targeted — cross-promo to Atlanta not viable.

## Cross-City Event Conflict (Aug 15, 2026)
| Event | City | State | Relevance |
|-------|------|-------|-----------|
| Dream Big Fresno | Fresno | CA | PRIMARY TARGET — Joe Morton (COO) speaking |
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | SAME-DAY COMPETITOR — no Oliabo speaker overlap |

**Action:** No cross-promo action required — Atlanta scout has no GA leads, GA contamination negligible.