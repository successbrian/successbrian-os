# Inventory-Based Enrichment Targeting (Aug 17, 2026)

## Shift from Priority Queue to Inventory Management

**Previous model:** VPs set priority queues, Enrichment Specialist executes.
**New model:** Enrichment Specialist manages **inventory levels** per campaign — target = 14 days of enriched leads.

## Inventory Metrics

| Metric | Target | Action |
|--------|--------|--------|
| `days_of_enriched_inventory` | ≥ 14 | Enrichment Specialist keeps it here |
| `days_of_enriched_inventory` | < 10 | **Urgent** — allocate workers now |
| `days_of_enriched_inventory` | > 21 | **Pause** — don't waste quota/API calls |

**Daily consumption rate** = how many leads VPs pull per day for outreach. Measurable per campaign from `people.pipelines` stage transitions.

## Daily Inventory Job (04:00)

1. Scan all active campaigns in `people.pipelines` (stages: `to_enrich`, `enriching`, `enriched`)
2. Calculate `days_of_inventory = enriched_count / daily_consumption_rate` per campaign
3. Allocate Vera workers to campaigns with lowest `days_of_inventory` first
4. Stop when all campaigns ≥ 14 days or quota exhausted
5. Publish `enrichment_inventory_report` (Telegram / DB / AnythingLLM)

## Simpler than Priority Queues

No need for VPs to write priority queues. Enrichment Specialist just needs:
- List of active campaigns (from `people.pipelines` distinct pipeline names)
- Daily consumption rate per campaign (from stage transition velocity)
- Current enriched count per campaign

Then it's pure math: who's closest to stockout gets workers first.

## Cross-Tenant Dedupe Still Applies

Same person in Oliabo edina + GotBackup + TrafficStreemz pipelines → enrich once, benefit all three. Inventory is tracked per campaign, but enrichment work is shared.