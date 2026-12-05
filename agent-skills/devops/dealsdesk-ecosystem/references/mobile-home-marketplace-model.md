# Mobile Home Marketplace Model — Productization Worked Example

## Business Model
A nationwide mobile home deal board that:
- Aggregates listings from MHBay, Craigslist, FB Marketplace, HUD repos, bank repos
- Grades them (price vs comps, repair estimate, rental ROI)
- Shows photos/price/condition/ARV/ROI but **withholds address and owner name**
- Captures visitor identity when they click "I want this" → form with name, email, phone, intent

## Primary vs Secondary Revenue
- **Primary (not for subscribers):** Lead capture for Brian's own buyer/renter pipeline
- **Secondary (for subscribers):** Weekly graded deal alerts at $295-395/yr

## Pricing Ladder
- Sticker: $395.95/yr
- Gate 1 (no trial / buy now): $349.95/yr ("save $50")
- Gate 2 (14-day trial, Day 10 offer): $295.95/yr — 4-day countdown ("save $100")
- Gate 3 (missed both): $395.95/yr, occasional 10% coupons

## What Subscriber Gets
Weekly graded deal alerts. Pre-vetted with estimated repair costs, comps, rental ROI.
Not the buyer list. Not the sourcing methods. Not the assignment contracts.

## What We Keep
Buyer list, renter list, sourcing methods, assignment contracts, DealsDesk (crown jewel).

## Target: 100-500 subscribers = $29,500 - $147,500/yr recurring.

## Build Order
1. Scraper (MHBay, Craigslist, repo sources → raw deals table)
2. Grading engine (price vs comps, repair estimate, rental ROI)
3. Email delivery (weekly top 5-10)
4. Landing page (14-day trial, pricing ladder)
5. Day 10 automation (countdown email sequence)
6. Payment collection (Stripe/PayPal)

## Competitive Landscape (Jul 12, 2026)
- MHVillage (~22K listings, full address/info public, classifieds model, no grading, no lead gating)
- MH Giant (same model, family-owned)
- Mobile Home Living (blog, no marketplace)
- No one does: graded deal alerts with address withheld + lead capture + buyer list building

## Key Insight: One Fact, Many Frames
The same product (e.g., GotBackup) needs different framing per niche. In a health/wellness niche, the hook is privacy — "if your health CRM data is on Google Drive, it's AI training data. GotBackup encrypts it." In a real estate niche, the hook is deal security — "don't lose your contracts." Each niche workspace should have niche-specific framing of shared products.
