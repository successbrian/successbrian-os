# Supplier Inventory Scraper Pattern

## Setup (DealsDesk)

1. Identify supplier eBay store URL
2. Create scraper cron job: `dealsdesk-scraper-<supplier>`
3. Schedule: every 6 hours (midnight, 6am, noon, 6pm)
4. Scrape categories: CPUs, GPUs, RAM, SSD, PSU, chassis, NVMe, network switches
5. Parse titles for component names, specs, conditions
6. Store in `dealsdesk.price_reference` with source attribution
7. Flag items with no source URL for manual review

## Key Suppliers

### Core 4 Solutions
- Location: 20 min from Chaska, MN
- eBay store: 18.7K+ items
- Rating: 99.9% positive
- Type: Enterprise ITAD, direct pickup
- Advantage: Kills shipping costs and eBay 13.25% fees
- Categories: CPUs, GPUs, RAM, SSD, PSU, chassis, switches, NVMe, Optane

### Wheeler Dealer Inc
- eBay store: 42K+ items
- Broader catalog, less specialized

## Scraper Output Format

```sql
INSERT INTO dealsdesk.price_reference 
  (category, component_name, specification, condition, avg_price, min_price, max_price, source, source_url, fetched_at)
VALUES 
  ('GPUs', 'Tesla M40 24GB', '12GB GDDR5, passive cooler', 'used', 45.00, 35.00, 80.00, 'Core 4 Solutions eBay', 'https://www.ebay.com/itm/...', '2026-08-02');
```

## Pitfalls

- **Scraper title parsing is fragile.** "Dallas Clean Pc Priced Cheap And Ready" cannot be parsed. Fix the title parser before expanding to more suppliers.
- **No source URLs on some entries.** The scraper didn't capture URLs initially. New entries must have URLs.
- **Stale data.** Prices older than 7 days need re-verification via Gemini.
- **Test data contamination.** Ensure scraper output is tagged with source and fetched_at before inserting.