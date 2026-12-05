# C101 — Oliabo Nashville Scout Cycle Snapshot
**Cycle Time:** 2026-07-13T01:21:53Z
**Agent:** oliabo-nashville (Hermes cron profile)

## Pipeline State

| Metric | Value | vs C100 |
|--------|:-----:|:-------:|
| Pipeline Table (`people.pipelines`) | **416,049** | **+43** |
| Email-verified (`people.emails` join) | **83,428** | **+43** |
| Sent (`email_tracking`) | **16,472** | Unchanged |
| Status | suspect | Stable |
| Hub Fleet | 11 active / 11 known | -1 active |

## Cycle Activity

| Activity | Count | Detail |
|----------|:-----:|--------|
| New leads inserted | **21** | Woodmont Christian Church staff (WPBakery extraction) |
| Pipeline links created | **21** | `people.pipelines` with status='suspect' |
| Email records created | **21** | `people.emails` with validation_status='valid' |

## Woodmont Christian Church Staff (21 inserted)

| Name | Role | Email |
|------|------|-------|
| Clay Stauffer | SENIOR MINISTER | cstauffer@woodmontcc.org |
| Farrell Mason | Minister of Pastoral Care | farrellmason@yahoo.com |
| Jay Hutchens | Executive Minister | jayhutchens@woodmontcc.org |
| Roy Stauffer | Minister to Older Adults | rstauffer@woodmontcc.org |
| Justin Gung | Minister of Pastoral Counseling | jgung@woodmontcc.org |
| Michael Graham | MUSIC DIRECTOR | mgraham1750@gmail.com |
| Moriah Domby Pirtle | Director of Young Adult Ministries | moriah@woodmontcc.org |
| Abby McLean | Director of Children's Ministry | abby@woodmontcc.org |
| Katie Gossage | High School Youth Director | katie@woodmontcc.org |
| Russell Carpenter | Youth Ministry Assistant | russell@woodmontcc.org |
| Ashley Buchanan | Assistant Children's Minister | ashley@woodmontcc.org |
| Tammy Morgan | Connections Director | tammy@woodmontcc.org |
| Andra Moran | Creative Director, The Bridge | andra@andramoran.com |
| Jerry Johnson | MISSIONS DIRECTOR | jerry@woodmontcc.org |
| Chris Beck | Business Administrator | cbeck@woodmontcc.org |
| Amber Moss | Executive Assistant | amber@woodmontcc.org |
| Steven Quinn | A/V Director | av@woodmontcc.org |
| Nikki Alvarado | Social Media Coordinator | nikki@woodmontcc.org |
| Sam Marsh | Facilities Manager | smarsh@woodmontcc.org |
| Jan Anderson | Administrative Assistant | jan@woodmontcc.org |
| Sam Bartholomew | Interim Communications Director | samb@woodmontcc.org |

**Filtered out:** Anne Mitchell (personal email da6223mitch@bellsouth.net), Vicki Askew (wrong email — ashley@woodmontcc.org)

## Sources Attempted (No Yield)
- bellemeadeumc.org/staff — info@ only
- scarrittbennett.org/staff — 2 role-based emails
- hillcrestnashville.org/staff — info@ only
- nashvillehealth.org — 1 staff email only
- nashvillechamber.com — no mailto links
- DuckDuckGo web_search — confirmed useless for Nashville person discovery

## A2A Reports Sent To
- altair ✅
- meghan-alpha ✅
- oliabo-lead ✅

## Known Issues
1. **Event Calendar Gap** — 0 upcoming events in `people.events` vs 12 in campaign references
2. **`people.pipelines` has no unique constraint** — duplicates accumulate on repeated inserts
3. **`people.emails` uses `validation_status TEXT`** — use 'valid', 'invalid', 'pending' values
