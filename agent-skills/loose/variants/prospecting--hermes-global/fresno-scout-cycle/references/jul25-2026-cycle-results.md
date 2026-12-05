# Fresno Scout Cycle Results — July 25, 2026

## A2A Hub Status
- Fleet Known: 12 agents
- Fleet Active: 10 agents (hub reported 11, poll showed 10)
- Oliabo variants active: oliabo-drjerry-zoom, oliabo-edina, oliabo-fresno, oliabo-lead, oliabo-mankato, oliabo-duluth

## Pipeline Metrics Verified

| Metric | Count |
|--------|-------|
| Total Pipeline (oliabo_fresno) | 137,504 |
| CA-Only Pipeline | 137,043 |
| Out-of-State Contamination | 461 |
| Wellness Leads CA | 1,784 |
| MLM Consultants CA | 8 |
| High-Score Prospects (lead_score≥50) CA | 6,120 |
| Ecosystem Fresno Metro | 392 |
| Email Coverage (CA leads with email) | 76,933 |

## Out-of-State Contamination Breakdown
| State | Count |
|-------|-------|
| TX | 179 |
| NM | 167 |
| TN | 25 |
| FL | 15 |
| OH | 13 |
| CO | 12 |
| IL | 7 |
| SD | 6 |
| PA | 3 |
| (NULL state) | 33 |
| **Grand Total** | **461** |

## Cross-City Scout Status (Jul 25, 2026)
- oliabo-atlanta: **NOT REGISTERED** on hub
- oliabo-nashville: **NOT REGISTERED** on hub
- oliabo-chicago: **NOT REGISTERED** on hub

All cross-city scouts are REGISTERED but OFFLINE for their target states. Atlanta scout has 0 GA leads (all 100 are CA-contaminated).

## GA Contamination in Ecosystem Central
- 1,592 GA leads with any contact (1,499 with email)
- 1,443 GA leads with wellness/MLM keywords in notes field
- Atlanta pipeline: 0 GA leads

## Event Verification
Both events confirmed in database for Aug 15, 2026:
- Women's Wellness & Wealth Expo & Retreat — Atlanta, GA (same-day competitor)
- Dream Big Fresno — Fresno, CA (target event)

Cross-promo to Atlanta: **NOT VIABLE** — same-day competitor event + Atlanta scout has 0 GA leads

## Execution Notes
- Heartbeat: SUCCESS (status: active, clean response)
- A2A message/send: Working (sent=true to both altair and meghan-alpha)
- All metrics verified via direct psql queries using successbrian role
- ecosystem_central query uses location_city/location_state columns
- No pending directives addressed to oliabo-fresno