# Build Tracking & Pricing Pipeline — Reference
## Established August 1, 2026

### Key Tables (all in ecosystem_central)

| Table | Schema | Purpose |
|-------|--------|---------|
| builds | dealsdesk | 21 builds tracked with mobo/cpu/ram_goal/cost |
| build_items | dealsdesk | Components per build with item_status |
| build_workloads | dealsdesk | What each build runs (separate table, one per workload) |
| build_decisions | dealsdesk | Audit log of build decisions |
| price_reference | dealsdesk | 59+ verified prices from Gemini, Core 4, eBay |
| supplier_crm | public | 22 suppliers including Core 4, wheelerdealerinc |
| supplier_inventory | dealsdesk | Auto-scraped listings (cron every 6hr) |
| platform_comparison | dealsdesk | View comparing $/core, $/GB across platforms |
| score_all_builds() | dealsdesk | Function ranking builds by strategic value × readiness × budget |
| ecosystem_budget | dealsdesk | Monthly budget tracking ($1,600/mo) |

### Build Statuses
`planning → components_priced → parts_ordered → building → deployed → retired`
Plus: `dream` for future aspirational builds (priority 5)

### Quick Queries

```sql
-- All builds with specs
SELECT priority, name, status, estimated_cost, motherboard, cpu, ram_goal 
FROM dealsdesk.builds ORDER BY priority, id;

-- What needs to be purchased
SELECT b.name, bi.component_name, bi.quantity, bi.item_status
FROM dealsdesk.build_items bi
JOIN dealsdesk.builds b ON b.id = bi.build_id
WHERE bi.item_status IN ('needed','priced')
ORDER BY b.priority, b.id;

-- Gemini-verified prices only
SELECT component_name, avg_price, source, fetched_at 
FROM dealsdesk.price_reference 
WHERE source = 'Gemini Pro' ORDER BY fetched_at DESC;
```

### Price Quality Tiers
- **SOLD(14)**: Backed by eBay sold comps (14 sales)
- **ASK(23)**: Backed by active asking prices only
- **est**: Gemini estimate, not verified
- **NEEDS GEMINI**: No pricing at all
- **Brian Lathe**: Brian's own research (trusted source)

### Verification Pipeline
1. **Penny Pre-Verify** (hourly, free): SearXNG search for prices on items with no market_value
2. **Gemini Verify** (4am daily, limited API): Reads actual Craigslist pages, compares to database
3. **Penny Monitor** (every 6hr, free): Checks verified listings are still live
4. **fraud_check** view: Auto-flags suspicious pricing (TOO GOOD, PLACEHOLDER, SCAM)

### Core 4 Solutions (Local — 20 min from Chaska)
- Eden Prairie, MN. 18.7K eBay items, 99.9% positive.
- Key items: EPYC 7402 @ $49.95, E5-2680 V4 @ $20, 920W PSU @ $29, 2400W PSU @ $39
- Direct pickup potential = no shipping, off-eBay = no 13.25% fees
