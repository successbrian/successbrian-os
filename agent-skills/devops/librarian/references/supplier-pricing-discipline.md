# Supplier Pricing Discipline — Aug 2026

## Rule: Brian's research goes in the database immediately

When Brian mentions a supplier or pricing during a session, log it NOW. Do not wait for DealsDesk. Do not "come back to it later."

## Example: Core 4 Solutions (Aug 1, 2026)

Brian said "Core 4 Solutions in Eden Prairie lists EPYC for $49.95. I could get them for $45."

Altair checked the database — nothing. Zero EPYC pricing. Zero Core 4 Solutions. This is exactly what Brian had been asking for.

**What should have happened:**
1. As soon as Brian mentioned the supplier name and price, log it
2. INSERT into `price_reference` with source = "Brian Lathe — local supplier"
3. INSERT into `supplier_crm` with company name, city, specialties
4. Then ask follow-up questions

## Pattern for logging local supplier pricing

```sql
-- 1. Log the supplier
INSERT INTO public.supplier_crm (company_name, contact_name, platform, notes, trust_score, city, state, specialties)
VALUES ('<name>', 'TBD — Brian has contact', 'local', '<notes>', 8, '<city>', '<state>', ARRAY['<specialty1>','<specialty2>']);

-- 2. Log the price
INSERT INTO dealsdesk.price_reference (category, component_name, specification, condition, avg_price, min_price, max_price, source, fetched_at)
VALUES ('CPU', '<chip model>', '<specs>', 'used', <price>, <min>, <max>, 'Brian Lathe — local supplier', CURRENT_DATE);
```

## Key supplier CRM columns
- company_name, city, state, platform (local/ebay/craigslist)
- trust_score (1-10, Brian's judgment)
- specialties (ARRAY)
- website (URL to listing or company site)
- notes (free text — dump everything Brian says)

## When prices come from eBay listings Brian found
- Log the eBay item number in source_url
- Tag source as "<seller_name> (eBay)"
- Log the seller in supplier_crm if they're a repeat source

## Anti-pattern
Doing research, finding nothing in the database, and moving on without logging Brian's data. The database being empty is the problem — fill it.
