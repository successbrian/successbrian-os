# Pipeline Disconnect Patterns (June 2026 Analysis)

Observed data patterns that inform training question generation:

## Database Discrepancies

### leads_raw vs enrichment_queue (DISCONNECT)
- leads_raw: 138,264 pending | 15,263 enriched | 10,263 failed | 138 new
- enrichment_queue: 0 records (completely empty)
- leads_enriched: 311,398 pending | 28,462 enriched | 2,524 suspect
- **Inference for training**: Enrichment inserts directly into leads_enriched, bypassing enrichment_queue. This suggests either: (a) the queue was a design artifact that was never implemented, (b) enrichment runs but doesn't queue, or (c) the pipeline evolved and the queue became stale. Training questions should ask about intentional design vs accidental disconnect.

### MLM Affiliation Sparsity
- people.mlm_affiliations: 21 records
- leads_db total: 1.77M people
- **Inference for training**: Either MLM detection runs rarely, or the table was never populated from enrichment. Questions should probe detection timing and value prioritization.

### SearXNG Queue vs Raw Pending
- searxng_queue: 13 pending (priority=2, dates June 12-15)
- searxng_raw: 21,432 pending (dates June 12-27)
- **Inference for training**: The query queue is curated high-value work; raw_pending is bulk collection. Questions should distinguish between submission and consumption rates.

## Hardware State vs Documentation

### Bravo Discrepancy
- MEMORY.md / training notes: "Bravo arrives July 4"
- hardware_inventory: No "Bravo" entry, only "PNY SSD in transit"
- **Inference for training**: Multiple procurement tracks. Questions should probe consolidation strategy and tracking systems.

## Campaign Tracking Gaps

### Zero Progress Records
- campaign_progress: 5 records, all show "boilerplate status and zero leads_contacted"
- campaign_leads table exists empty
- **Inference for training**: Either campaign tracking is aspirational, or the system never connected campaigns to actual lead data. Questions should ask about activation trigger.

## Rate Limiting Signals

### Outreach Mismatch
- outreach_queue: 13,757 pending | 13,245 routed | 609 failed | 48 generated
- No email infrastructure (outbound_email table doesn't exist)
- **Inference for training**: Outreach counting may be upstream-ready, downstream-deferred. Questions should probe intermediate state management.

## New Observations (2026-06-27)

### fl_agents Pipeline Stall
- fl_agents: 596,646 total records, ALL pending status
- **Inference for training**: Either scraper never completed, or processing logic is missing. Questions should probe threshold criteria for "complete" status.

### Training Run State Capture
- Training run #27: step 443/709, loss 0.600557, runtime 65 hours
- **Inference for training**: This is mid-training; questions should ask about checkpoint strategy, early stopping decisions, and loss curve interpretation.

### Scraper Timestamp Anomaly
- muncheye_launches: 597 records, all with identical timestamp (2026-04-29)
- **Inference for training**: Scraper stalled 2 months ago; questions should ask about detection thresholds and automation monitoring.

### Hardware Inventory Reality Check
- hardware_inventory: 9 machines recorded (down from earlier counts)
- Bravo still not listed (only "PNY SSD marked in transit")
- **Inference for training**: Procurement tracking is manual/incomplete; questions should probe consolidation criteria.