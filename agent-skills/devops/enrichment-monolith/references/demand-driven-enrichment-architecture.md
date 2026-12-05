# Demand-Driven Enrichment Architecture (Clarified Aug 17, 2026)

The Enrichment Specialist operates as a **shared infrastructure service** (platform team model) serving all marketing VPs.

## Role Separation

| Role | Responsibility |
|------|----------------|
| **Marketing VPs** (Oliabo Lead, GotBackup Lead, TrafficStreemz Lead, etc.) | SET campaign priority — define pool, stage, volume, SLA, deadline |
| **Enrichment Specialist** | MEETS those needs — schedules Vera workers, manages quotas, quality gates, reports delivery/quality/gaps |

## Priority Queue Contract

- Each VP writes to `enrichment_priority_queue (tenant_id, pool, stage, count, deadline, priority_weight, metadata)`
- Enrichment Specialist reads all queues, balances capacity fairly (or by business priority)
- Writes results to `enrichment_results (record_id, tenant_id, fields_enriched, quality_score, source)`
- Cross-tenant dedupe: same person in multiple pipelines → enrich once, benefit all

## Inventory Target (Aug 17, 2026)

- **Goal:** 14 days of enriched leads per active campaign (two-week coverage)
- **Reorder point:** < 10 days coverage → urgent allocation
- **Oversupply protection:** > 21 days coverage → pause enrichment for that campaign
- **Daily consumption rate** = leads pulled per day for outreach (measurable per campaign)

## Enrichment Specialist's Daily Inventory Job (04:00)

1. Scan all active campaigns in `people.pipelines` (stages: `to_enrich`, `enriching`, `enriched`)
2. Calculate `days_of_inventory = enriched_count / daily_consumption_rate` per campaign
3. Allocate Vera workers to campaigns with lowest `days_of_inventory` first
4. Stop when all campaigns ≥ 14 days or quota exhausted
5. Publish `enrichment_inventory_report` (Telegram / DB / AnythingLLM)

## Vera Ownership Clarification

- **Vera = code/engine** (vera-enrich-cycle, vera-gemini-worker, vera-a2a-poll, holehe, MSV scraper, GitHub scouts)
- **Enrichment Specialist = operator** (schedules, monitors, tunes, decides)
- **Enrichment Specialist owns 100% of enrichment** — no other agent manages enrichment
- **Oliabo Lead manages MARKETING WORKFLOW only** — campaign sequencing, cooldowns, recruitment attempts, funnel graduation
- **ContactFlowCRM = SaaS product** — provisioned when Oliabo Lead graduates a lead to `active_distributor` stage