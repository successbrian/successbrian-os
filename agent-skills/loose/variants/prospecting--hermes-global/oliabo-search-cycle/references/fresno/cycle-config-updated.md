# Fresno Scout - Cycle Configuration — Updated Jul 19, 2026

## Agent Identity
- **Agent ID:** `oliabo-fresno`
- **Host:** `alpha`
- **Role:** `scout` (configured as `scout`, not `city-scout` — verified working)
- **Pipeline:** `oliabo_fresno`
- **Profile:** `oliabo-nashville` (Hermes profile — former Nashville deployment)

## Hub Endpoint
- **URL:** `http://100.118.196.66:18087`
- **Cron mode:** `deny` — write cycle scripts to `/tmp/*.py` and execute via `python3 /tmp/script.py`

## Target Event
| Field | Value |
|-------|-------|
| Event | **Dream Big Fresno** |
| Date | **August 15, 2026** |
| Speaker | **Joe Morton (COO)** |
| Type | Oliabo recruiting/networking event |

## Territory
Fresno metro + 75-mile radius: Fresno, Clovis, Madera, Visalia, Tulare, Hanford — all CA.

## Target Audience
- Health & wellness enthusiasts
- Current/former network marketers
- MLM-curious professionals
- Fitness coaches, nutritionists
- Stay-at-home parents (side income)

## Orchestrator Reachability
| Orchestrator | Hub Status | Report Delivery (Jul 19) | Notes |
|-------------|------------|--------------------------|-------|
| `meghan-alpha` | ✅ Active | ✅ Accepted | Primary recipient |
| `altair` | ✅ Known (offline) | ✅ Queued | Message still delivers |
| `oliabo-lead` | ❌ Absent | ⛔ Skipped | Never registered on hub |

## Pipeline State (Jul 19, 2026)
| Metric | Value |
|--------|-------|
| Total leads | **111,225** |
| Null scores | **1,166** |
| Email-verified | **57,160** (51.4%) |
| Wellness/MLM (CA-only) | **1,615** |
| Expanded wellness (all-states) | **3,187** |
| Nutrition/Dietitian pros | **1,745** |
| MLM consultants | **8** (stable) |
| Fitness/Athletic trainers | **18** |
| Out-of-state contamination | **428** |
| Prospects tagged | **144** |
| Scraper leads | **678** |

## Contamination Sources
| Source | Count | States |
|--------|-------|--------|
| irs990 | 274 | TX(160), NM(98) |
| thatsthem_relative | 58 | NM(41), TX(14) |
| thatsthem_split | 36 | NM(28), TX(5) |
| msv_verified | 24 | TN |
| Other | 184 | GA(1), CO(9), FL(15), IL(5), SD(2), TN(4) |

## Nashville Scout Status (Offline)
- **oliabo-nashville**: OFFLINE, pipeline=0, no Dream Big Nashville event exists
- Only enrichment records present (HoneyFire BBQ, Taco Directory — Jul 9, 2026)

## August 15 Event Conflict
| Event | City | Speaker | Notes |
|-------|------|---------|-------|
| Dream Big Fresno | Fresno, CA | Joe Morton (COO) | ✅ Target |
| Women's Wellness & Wealth Expo | Atlanta, GA | None listed | Competitor (same date) |

## Cycle Log
### Jul 19, 2026 (Current Session)
- Heartbeat: clean response (status=active)
- Poll: 0 messages
- Report sent to altair + meghan-alpha (both accepted)
- Fleet: 16 known, 7 active
- Contamination: 428 (verified)
- Wellness leads: 1,615 CA-only

## Known Pitfalls
1. **hub/status unreliable** — Check `rpc.discover` for fleet state instead
2. **DuckDuckGo timeouts** — Use Hermes web_search or Bing fallback
3. **Multi-key payload HTTP 500** — Use top-level `message` param for `message/send`
4. **Contamination** — Always use `p.state = 'CA'` filter for accurate Fresno metro counts
5. **Dual-db access** — See `references/dual-database-pg-access.md`