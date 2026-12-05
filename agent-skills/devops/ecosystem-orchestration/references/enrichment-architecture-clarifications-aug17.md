# Enrichment Architecture Clarifications (Aug 17, 2026)

## Role Separation Matrix

| Agent | Domain | Owns |
|-------|--------|------|
| **Enrichment Specialist** | Shared Infrastructure Service | Vera engine scheduling, quota management, quality gates, cross-tenant dedupe, inventory targeting |
| **Oliabo Lead** | Marketing Workflow | Campaign sequencing, cooldowns, recruitment attempts, funnel graduation, ContactFlowCRM provisioning trigger |
| **GotBackup Lead** | Marketing Workflow | Campaign priority queue for GotBackup pipeline |
| **TrafficStreemz Lead** | Marketing Workflow | Campaign priority queue for TrafficStreemz pipeline |
| **Other Marketing VPs** | Marketing Workflow | Their respective campaign priority queues |

## Vera = Code, Enrichment Specialist = Operator

```
Enrichment Specialist (agent)
        │
        ├──► vera-enrich-cycle (orchestrator cron)
        ├──► vera-gemini-worker (Gemini API fleet)
        ├──► vera-a2a-poll (A2A hub coordination)
        ├──► holehe (email/phone verification)
        ├──► MSV scraper (social profiles)
        └──► GitHub commit scouts (crypto, forex, health, options)
```

**Enrichment Specialist owns 100% of enrichment.** No other agent manages enrichment.
**Oliabo Lead owns MARKETING WORKFLOW only** — campaign sequencing, cooldowns, recruitment attempts, funnel graduation.

## Demand-Driven Priority Queue

Each VP writes to `enrichment_priority_queue (tenant_id, pool, stage, count, deadline, priority_weight, metadata)`.

Enrichment Specialist reads all queues, balances capacity fairly, writes to `enrichment_results (record_id, tenant_id, fields_enriched, quality_score, source)`.

Cross-tenant dedupe: same person in multiple pipelines → enrich once, benefit all.

## Inventory-Based Enrichment Target

- **Goal:** 14 days of enriched leads per active campaign (two-week coverage)
- **Reorder point:** < 10 days coverage → urgent allocation
- **Oversupply protection:** > 21 days coverage → pause enrichment for that campaign
- **Daily consumption rate** = leads pulled per day for outreach (measurable per campaign)

**Daily Inventory Job (04:00):**
1. Scan all active campaigns in `people.pipelines` (stages: `to_enrich`, `enriching`, `enriched`)
2. Calculate `days_of_inventory = enriched_count / daily_consumption_rate` per campaign
3. Allocate Vera workers to campaigns with lowest `days_of_inventory` first
4. Stop when all campaigns ≥ 14 days or quota exhausted
5. Publish `enrichment_inventory_report`

## ContactFlowCRM = SaaS Product

- Hosted on Brian's servers
- Distributors log in, manage THEIR leads, run THEIR workflows, send THEIR emails (via their SMTP/Systeme.io)
- Provisioned when Oliabo Lead graduates a lead to `active_distributor` stage
- Brian earns: Systeme.io 60% lifetime affiliate + platform stickiness
- Brian does NOT manage their campaigns — provides the platform only