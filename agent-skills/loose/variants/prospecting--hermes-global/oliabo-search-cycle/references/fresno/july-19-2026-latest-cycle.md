# Fresno Scout - Latest Cycle Metrics (Jul 19, 2026)

## A2A Hub Cycle Execution
- **Hub uptime**: 362,662s (~4.2 days)
- **Fleet**: 16 total, 7 active, 3 stale, 6 offline
- **Messages received**: 0 directives
- **Report delivered**: altair, meghan-alpha (both accepted)

## Pipeline Metrics
| Metric | Value |
|--------|-------|
| Total leads | **117,598** |
| Email-verified (primary_email) | **57,027** (48.5%) |
| Wellness/Health/Fitness (CA-only) | **1,784** |
| MLM consultants | **8** |
| Fitness/Athletic trainers | 18 |
| Prospects tagged | 144 |

## Contamination Status
| Source | Out-of-state Count |
|--------|-------------------|
| irs990 | 274 (TX:160, NM:98) |
| thatsthem_relative | 58 (NM:41, TX:14) |
| thatsthem_split | 36 (NM:28, TX:5) |
| msv_verified | 24 (TN) |
| Other sources | 184 |
| **Total contamination** | **428** |

## Nashville Scout Status
- **oliabo-nashville**: OFFLINE, pipeline=0, role=city-scout
- **No Dream Big Nashville event exists** in database
- Only BBQ/Taco directory enrichment records present (Jul 9, 2026)

## August 15, 2026 Event Conflict
| Event | City | Speaker | Status |
|-------|------|---------|--------|
| Dream Big Fresno | Fresno, CA | Joe Morton (COO) | ✅ Target |
| Women's Wellness & Wealth Expo | Atlanta, GA | None listed | Competitor |

## Scout Actions Taken
1. Heartbeat sent with status=active (clean response, no spurious error)
2. Poll returned 0 messages
3. Metrics queried via PostgreSQL (timeout workaround: individual fast queries)
4. Report sent to orchestrators via A2A message/send with top-level `message` param