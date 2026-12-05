# Cycle #255 -- FL Real Estate: 7 New Cities

**Date:** 2026-08-10
**Leads deployed:** 7 (#2463-#2469)
**Pipeline:** FL real estate from `lead` table in `people_unified`

## Cities Deployed

| # | Agent | Brokerage | City | County | Agents in DB |
|---|-------|-----------|------|--------|-------------|
| 2463 | Sharkey | Compass Homes and Land LLC | Inglis | Levy | 3 |
| 2464 | Arenas | LX Properties Florida LLC | El Portal | Miami-Dade | 3 |
| 2465 | Sanford | eXp Realty LLC | Sorrento | Lake | 3 |
| 2466 | Davis | Sand Dollar Referrals LLC | Lady Lake | Lake | 3 |
| 2467 | Kitchens | Platinum Properties by Beck LLC | Fruitland Park | Lake | 3 |
| 2468 | Grant | Empire Network Realty Associates Inc | Dundee | Polk | 3 |
| 2469 | Abreu | LPT Realty LLC | Polk City | Polk | 4 |

## Milestones

- **41.8% penetration:** 284 of 679+ cities
- **Lake County TRIPLE:** Sorrento, Lady Lake, Fruitland Park -- highest single-cycle Lake County density ever
- **Polk County DOUBLE:** Dundee (historic citrus HQ) + Polk City (Green Swamp headwaters)
- First Inglis: Levy County Nature Coast, Withlacoochee River/Cross Florida Greenway
- First El Portal: Miami-Dade's second-smallest municipality, Tequesta Indian Mound historic village
- First Sorrento: Lake County Italian-named citrus hamlet, eXp Realty cloud brokerage
- First Lady Lake: Original gateway to The Villages, largest US retirement community
- First Fruitland Park: Southern The Villages expansion corridor
- First Dundee: Polk County historic citrus headquarters
- First Polk City: Green Swamp headwaters (four major FL rivers originate here)

## Geographic Spread

7 counties, 5 metro regions:
- **Nature Coast** (1): Inglis/Levy
- **South Florida** (1): El Portal/Miami-Dade
- **Central Florida Lake Country** (3): Sorrento/Lake, Lady Lake/Lake, Fruitland Park/Lake
- **Central Florida Ridge** (2): Dundee/Polk, Polk City/Polk

## Technique Notes

- **SECOND-BATCH CROSS-REFERENCE required:** At 40.8% penetration, the first batch of 25 HAVING-COUNT candidates (3-12 agents) yielded only 8 cities not immediately recognizable as deployed. After content-level cross-reference, only 4 were truly fresh (Inglis, Sorrento, Lady Lake, Fruitland Park). A SECOND batch was required to reach 7 fresh cities, adding El Portal, Dundee, and Polk City. At this penetration level, assume 2-batch minimum.
- 60%+ visual-conflict rate on first batch -- many cities are recognizable as already-deployed without grep
- Nashville appearing in FL query results (4 agents) -- data-quality issue in DB, filter manually
- All 7 cities had exactly 3-4 agents in DB -- the sweet spot for single-agent-per-city picks
- No new counties opened this cycle (all 7 cities in already-opened counties)
- Backup created: `leads-found.md.bak.cycle255`
- Clean insertion, zero 7-pipe contamination, header updated via patch

## Pipeline After Cycle

- Total leads: 833
- FL cities deployed: 284 of 679+ (41.8%)
- Counties opened: 43 of 67 (64.2%)
- Enrichment backlog: 294 leads across 44 cycles
- n8n-fresno: Running (6+ days uptime)
