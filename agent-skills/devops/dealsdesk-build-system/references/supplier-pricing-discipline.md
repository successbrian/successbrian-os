# Supplier Pricing Discipline
## Lesson from Aug 1, 2026 Session

### The Problem
Brian mentioned Core 4 Solutions in Eden Prairie with EPYC CPUs at $45-50. I had zero data. The database had 21 other suppliers tracked but Core 4 was missing entirely. Brian had been telling me to track suppliers and their pricing since Day 1.

### The Rule
When Brian mentions a supplier by name or shares pricing he's researched:
1. **Log it immediately** — don't wait, don't queue it for later
2. **Company name, city, state, platform** — as much as he shares
3. **Pricing with source** — "Brian Lathe — local supplier" is a valid source tag
4. **URL if available** — eBay store, website, etc.
5. **Trust score** — Brian's vouching = high trust

### What We Track
```sql
-- Supplier CRM
INSERT INTO public.supplier_crm (company_name, platform, notes, trust_score, city, state, specialties)
VALUES ('Supplier Name', 'eBay/local', 'What Brian knows', 8, 'City', 'ST', ARRAY['specialty1','specialty2']);

-- Pricing from Brian's research
INSERT INTO dealsdesk.price_reference (category, component_name, specification, condition, avg_price, source, fetched_at)
VALUES ('CPU', 'EPYC 7002 8-12 core', 'SP3, Core 4 Solutions pricing', 'used', 47.50, 'Brian Lathe — local supplier', '2026-08-01');
```

### Core 4 Solutions Case Study
- Missed: Brian mentioned them, I didn't log it
- Caught: He pushed back hard, I added them immediately
- Result: 59 items catalogued, 20-minute drive for local pickup, off-eBay deals possible
- Lesson: Brian does his own research. When he shares it, it goes in the database RIGHT THEN.

### Cherry-Picking Anti-Pattern
Brian pastes two full pages of search results. The correct response is to store ALL of them, not pick the "best" ones and discard the rest. He asked for the link to the Titan X specifically — that means he needs the full dataset to make his own judgment. Log everything. Let him filter later. The scraper will handle dedup and auto-parsing going forward; manual logging should be equally thorough.

### Supplier Inventory Automation
DealsDesk's supplier_inventory scraper (cron 207055346222) runs every 6hr. It auto-pulls listings from tracked suppliers and populates price_reference. But manual logging is still needed when Brian shares intel from sources the scraper can't reach (phone calls, local visits, in-person deals).