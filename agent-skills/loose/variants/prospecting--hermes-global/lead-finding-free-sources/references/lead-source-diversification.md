# Lead Source Diversification Strategy (Brian's Guidance — June 10, 2026)

## Strategy
Don't rely solely on obituaries. Layer in multiple source types that capture people at different life stages and intent levels.

## Source Categories

### 1. Daily Public Records — County-Level
| Source | What It Provides | Target Agency |
|--------|-----------------|---------------|
| Probate Court Filings | Estate executors, attorneys, heirs managing assets | Hennepin County District Court |
| Property Deed Transfers | Quitclaim deeds, affidavits of death from family members | County Recorder's Office |
| New Business Filings (DBAs/LLCs) | People actively starting ventures — high-intent | MN Secretary of State |
| Marriage & Divorce Licenses | Life transitions → change in needs | County Clerk / Local newspapers |

**Reality check:** Most county/state government portals now use bot protection (captchas, JS-rendered forms). Direct scraping is blocked for MN SOS, Hennepin County courts. Requires alternative access methods (bulk data requests, data.gov portals, or paid aggregators).

### 2. Professional & Community Activity
| Source | What It Provides | Notes |
|--------|-----------------|-------|
| Chamber of Commerce directories | Local business owners | Edina Chamber has member directory at edinachamber.com/directory (JS-rendered) |
| Professional licensing boards | Licensed contractors, nurses, realtors | State-level databases, most with searchable web portals |
| Newcomer/moving records | Property tax exemptions for new homeowners | Some counties publish these |

### 3. Digital Intent Signals
| Source | What It Provides | How |
|--------|-----------------|-----|
| Reddit niche forums | People asking "how do I start..." or complaining about current tools | SearXNG search with targeted queries |
| LinkedIn hiring/ promotions | People in career transitions — new needs | LinkedIn search |
| Google Alerts | New articles matching keywords | Automated email → webhook |

### 4. Implementation Priority
1. **Legacy.com obituaries** (already running daily 8am) — ~10K/day nationwide
2. **Pioneer Press obituaries** (already running daily 9am) — ~59/day local
3. **State business filings** (research phase) — most states block direct scraping; needs bulk data request or aggregator
4. **Chamber directories** (low priority) — mostly JS-rendered and blocked

### Cross-Referencing Strategy
Stack sources for quality: if a name appears in both a probate filing AND a LinkedIn profile, they have both need (life change) and means (professional activity).

### Automation
Use n8n or Python crons (same pattern as obit pipeline) for any source with an accessible data feed.
