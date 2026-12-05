# Pipeline Maturity Assessment

**Added:** Jul 12, 2026 (Atlanta session: 420K pipeline, 1 new lead from 18 checked)

## When Discovery Enters Diminishing Returns

When a metro pipeline is well-seeded (400K+ leads across all source types), additional discovery yields very few new real-person leads. Detection criteria:

| Signal | Threshold | Example |
|--------|-----------|---------|
| Church re-visit yield | ≤1 new from 18+ emails | Wieuca Road Baptist (Atlanta): 18 staff emails checked, 1 new |
| NPI suburb crawl yield | All 50+ suburbs have data | Atlanta: 78 suburbs × 14 taxonomies done |
| DuckDuckGo utility | 0 individual people per query | All cities: returns only tourism/Wikipedia |
| Pipeline growth rate | <0.1% per cycle | Atlanta: +1 from 420K after 1h search |
| Cycle-to-cycle delta | Flat for 3+ consecutive cycles | Atlanta C106→C122 all at ~420K |
| **Zero status progression** | **100% same pipeline status** | **Nashville Jul 12: 416K all `suspect`; 0 prospects after 16K+ emails sent — no status escalation at all** |

## Recommended Actions

### 1. Do NOT force discovery
Expanding radius (100mi+), scraping blocked sources, or tolerating junk data wastes cycle time. Craigslist, chamber directories, and generic web searches produce near-zero ROI on mature pipelines.

### 2. Pivot to enrichment
In a 420K pipeline, typically only 10% (41K) have emails. The remaining ~379K leads are phone-only or name-only. These need:
- Email enrichment via MSV or Meghan's pipeline
- Phone outreach campaigns (higher conversion rates for wellness events)
- Social profile discovery for Instagram/Facebook business accounts

### 3. Focus on events
Verify that discovered events are in the DB. Check for:
- New events on Eventbrite, Meetup, local expo calendars
- Existing events whose dates may need updating (date/venue confirmation)
- Events that have passed and need archiving

### 4. Report the maturity state to orchestrators
Include in the cycle report:
- Pipeline age (how many cycles at same size)
- Source diversity (which sources are represented)
- Enrichment gap (percent without email)
- Recommended pivot (enrichment vs discovery)
- **Status progression gap** — if 100% suspect with 0 moved to prospect after 10K+ sends, flag for orchestrator: the send pipeline may be effective at volume but not converting

### 5. Accept heartbeat-only cycles
A clean heartbeat with 0 messages and 0 new leads is a **successful cycle** on a mature pipeline. Not every cycle needs new discoveries.

## Proven Examples

| City | Pipeline Size | Maturity Signal | Date |
|------|:------------:|-----------------|------|
| Atlanta | 420,026 | Wieuca revisit: 1/18 new, stable for 17+ cycles | Jul 12, 2026 |
| Nashville | 416,006 | **100% suspect status** — 0 prospects after 16.5K emails sent; no status progression across any source | Jul 12, 2026 |
| Chicago | ~400K+ | Similar NPI/church exhaustion pattern | Jul 12, 2026 |

## When Discovery DOES Still Make Sense

- A new event type attracts a different demographic (e.g., senior expos, HBCU events)
- A new source type is discovered (e.g., a previously untapped directory API)
- An orchestrator provides a specific directive with search terms
- A competitor or partner publishes a new team/consultant directory
