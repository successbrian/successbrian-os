# Mobile Homes — Opportunity Model (Updated Jul 12, 2026)

## The Business Model

Not flipping. Three-layer opportunity:

### Layer 1: Tax Liens → Property Ownership
Buy tax liens ($500-2,000). If owner doesn't redeem within redemption period, foreclose and own the house. Big equity payoff. Low capital entry.

- Gordon County GA has 186 liens with specific addresses
- Some states (FL) let you buy leftover certificates online anytime — no auction needed
- Focus: liens where property has equity (ARV > lien + back taxes + repairs)
- Cash buyer list needed for properties you don't want to keep

### Layer 2: Mobile Home Rentals (Buy → Fix → Rent)
Buy cheap mobile homes (repos, bank-owned, private sales), fix them up, rent for ongoing cashflow.
- Buy: $3-10K (repo, HUD, private sale)
- Fix: $2-4K
- Rent: $600-800/mo
- Payback: ~12 months, then prints money
- Requires: lot rental agreement, basic rehab skills, tenant pipeline

### Layer 3: Deals Board + Buyer/Renter List Capture
Nationwide mobile home deals aggregation site — like DealsDesk for hardware, but for mobile homes.

**The real play: build the buyer/renter list first.**

- Scrape: MHBay, Craigslist, FB Marketplace, HUD repos, bank repo lists, park-owned inventory
- Grade: DealsDesk-style grading engine for mobile homes (condition, price vs comps, rental ROI)
- Surface: Best deals publicly on a website
- Capture: Every visitor tags as "buyer" or "renter" — both pipelines feed people.people
- Wholesale: Get contract as assignee → find buyer from list → assignment fee. No capital needed.
- Keep the best: If it doesn't assign fast, buy-fix-rent for cashflow.

**Data moat:** Mobile homes don't have a centralized MLS. Inventory is scattered across 6+ sources. Aggregation is the edge.

## Buyer vs Renter Pipeline

| Intent | Action | Outcome |
|--------|--------|---------|
| Buyer | Fills "I want to buy" form → added to cash buyer list | Wholesale pipeline: find deals, assign to buyer, collect fee |
| Renter | Fills "I want to rent" form → added to rental pipeline | Buy-fix-rent deals: know demand before investing |
| Both | Self-identified intent on site | Renters today = buyers in 12-18 months |

## Assignment Contracts (The Capital-Free Loop)

1. Find deal via scraping
2. Get contract as assignee ("I have the right to buy this")
3. Check buyer list — find pre-qualified buyer in 3 calls
4. Assign contract to buyer
5. Collect assignment fee — never need to fund the purchase

## Scraping Sources (Ranked by Deal Quality)

| Source | Type | Quality | Notes |
|--------|------|---------|-------|
| HUD repos | Gov't repo | High | Motivated seller, clear title |
| Bank repo lists | Financial repo | High | Need relationships or public feeds |
| MHBay.com | Marketplace | Medium | 30K+ listings, simple HTML |
| Craigslist | Peer-to-peer | Medium | High variability |
| FB Marketplace | Peer-to-peer | Medium | Hard to scrape, good leads |
| Park-owned inventory | Park sales | Medium | Must contact directly |
| MHBO.com | Directory | Low-Medium | Park summaries, not for-sale inventory |
| manufacturedhomes.com | New homes | Low | Builders, not repo/used market |

## Key Metrics

- Avg buy: $3-10K for repo/used
- Avg fix: $2-4K
- Rental cashflow: $600-800/mo per unit
- Assignment fee: $1-5K per wholesale deal
- Competition: Lower than single-family housing (no MLS, scattered data)

## Competitor Landscape (Investigated Jul 12)

- **MH Giant (mhgiant.com)** — Classifieds marketplace only. Listings, no grading, no buyer/renter list capture, no wholesale pipeline.
- **ManufacturedHomes.com** — New home sales only. No repo/used/rental inventory.
- **No player found doing the full stack:** aggregation + grading + dual buyer/renter capture + assignment + rental retention.

## The Full Stack (Our Unfair Advantage)

DealsDesk already has the pattern for this:
1. Scraper infrastructure (eBay → mobile home sources)
2. Grading engine (hardware prices → mobile home comps)
3. Alert system (deal alerts → buyer list blasts)
4. Multi-agent coordination (Altair finds → DealsDesk verifies → Oliabo/the ecosystem holds relationships)

The mobile home market is where hardware flipping was 6 months ago — fragmented, no aggregator, no grader, no pipeline.

## See Also

- `dealsdesk-ecosystem` skill — the same pattern for hardware flipping
- Real-estate-lead agent (currently in Phase 2 training)
- `lead-finding-free-sources` skill for general lead capture techniques
