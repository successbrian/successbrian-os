# Mobile Home Marketplace Model

**Last updated:** Jul 12, 2026
**Source:** Brian brainstorming session + competitive research

## Core Strategy

The site is NOT a SaaS product — it's a **lead capture system** disguised as a deal board. The SaaS subscription is secondary revenue.

**The real machine:**
1. Scrape fragmented sources (MHBay, Craigslist, FB Marketplace, HUD repos, bank repos)
2. Grade deals (price vs comps, repair estimate, rental ROI — same pattern as DealsDesk)
3. Post listings with: photos, price, year, size, condition, estimated ARV, estimated repair cost, estimated rental ROI
4. **WITHHOLD:** address, owner name, contact info
5. "I'm interested in this property" → form: name, email, phone, cash/pre-approved/financing, timeline
6. Now we know exactly who wants exactly what
7. Decision: wholesale to them (assignment fee) or buy it ourselves and rent to them

## Competitive Gap

| Site | Model | Address Visible? | Grading? | Lead Capture? | Buyer List? |
|------|-------|-----------------|----------|---------------|-------------|
| MHVillage | Classifieds | Yes | No | No | No |
| MH Giant | Classifieds | Yes | No | No | No |
| Mobile Home Living | Blog | Via links | No | No | No |
| **OUR SITE** | **Gated leads** | **No — form required** | **Yes** | **Yes** | **Yes — internal** |

## Pricing Ladder

- **Sticker price:** $395.95/year
- **Gate 1 (no trial, buy now):** $349.95/year ("save $50")
- **Gate 2 (14-day trial, Day 10 offer):** $295.95/year — 4-day countdown window ("save $100")
- **Gate 3 (missed both):** $395.95/year full price, occasional 10% coupons

## What Ships vs What Stays

**Subscribers get:** Weekly graded deal alerts. Pre-vetted with repair estimates, comps, rental ROI. 5-10 deals/week.

**We keep:** Buyer list, renter list, sourcing methods, assignment contracts, DealsDesk (crown jewel).

## Revenue Layers

1. **Wholesale assignment fees** — find deal, contract as assignee, match to buyer from list, collect fee. Zero capital.
2. **Rental cashflow** — buy the ones that don't assign fast, fix up, rent to renter list.
3. **Listing/Lead fees** — sellers pay for exposure to 500+ buyers, parks pay for tenant leads.
4. **Data moat** — mobile home transaction data nationally. After a year, you know which counties have the best deals.

## Tax Lien Complement

Tax liens are the equity-strike counterpart:
- Buy a $500-2,000 lien
- Wait redemption period
- Either get paid out with interest or own the house
- Florida model: leftover certificates available online anytime after auction — no competition

## Build Order

1. Scraper (MHBay, Craigslist, repo sources → raw deals table)
2. Grading engine (price vs comps, repair estimate, rental ROI)
3. Email delivery (weekly top 5-10)
4. Landing page (14-day trial, pricing ladder)
5. Day 10 automation (countdown email sequence)
6. Payment collection (Stripe/PayPal)

## Crown Jewel Rule

Same as DealsDesk: the full grading engine, buyer list, and sourcing methodology are private. Any productized version runs on a stripped-down tier of the same infrastructure.
