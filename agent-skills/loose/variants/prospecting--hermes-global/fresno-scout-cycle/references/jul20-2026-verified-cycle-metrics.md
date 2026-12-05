# July 20, 2026 - Fresno Scout Cycle Verified Metrics

## Execution Summary
- Cycle timestamp: 1784550704
- Hub: http://100.118.196.66:18087
- Agent: oliabo-fresno
- Host: alpha

## Pipeline Metrics (people_unified)
| Metric | Count |
|--------|-------|
| Total Pipeline | 137,504 |
| CA Email Verified | 76,933 |
| Wellness/Fitness Leads | 1,784 |
| MLM Consultants | 8 |
| High-Score (≥50) | 6,112 |

## Entry Method Breakdown
| Method | Count |
|--------|-------|
| fresno_auto_route | 67,963 |
| fresno_campaign_routing | 16,604 |
| (null/empty) | 52,937 |

## Out-of-State Contamination (Verified: ALL from fresno_auto_route)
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
| GA | 1 |
| **Total** | **428** |

## August 15, 2026 Events
| Event | City | State | Status |
|-------|------|-------|--------|
| Dream Big Fresno | Fresno | CA | Target event |
| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | Competitor event |

## Cross-City Scout Status
| Scout | Hub Status | Aug 15 Event |
|-------|------------|--------------|
| oliabo-fresno | active | Dream Big Fresno ✅ |
| oliabo-nashville | offline | **None** (last: Jun 26, Brentwood TN) |
| oliao-atlanta | offline | Competitor event |

## ecosystem_central Schema Note
The `ecosystem_central` database does NOT use `people.pipelines` - it has:
- `leads` table (no city column, different schema)
- `prospect_contacts` table (gamma_fleet schema)

**For pipeline metrics, always query `people_unified`**, not `ecosystem_central`. See `references/ecosystem-central-db-connection.md` for Fresno metro-specific queries.