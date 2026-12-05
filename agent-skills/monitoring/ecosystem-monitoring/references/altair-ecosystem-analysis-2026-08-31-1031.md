# Altair Ecosystem Analysis — 10:31 CDT :30 past hour (Aug 31 2026)

## Checks Performed
- DealsDesk outbox count in 24h (ecosystem_central.public.successbrian_outbox WHERE agent='dealsdesk')
- successbrian-svc daemon delivery status (journalctl)
- Meghan outbox count + content audit
- AnythingLLM API health (port 8089)
- Disk/memory usage (df -h, free -h)
- PostgreSQL activity (pg_stat_activity, table counts)
- Redis queue depth (LLEN successbrian:outbox)

## Key Findings

### DealsDesk
- 1 new outbox in 24h (snipe alert at 02:13: SUPERMICRO riser $27)
- 9 new eBay listings in 24h via marketplace_listings (source='ebay_typo_sniper')
- Pipeline: 5,042 SCRAPPED, 2,502 GRADED, 2,063 Steal, 369 Insane
- deal_pipeline status counts: SCRAPPED=5042, GRADED=2502
- Zero new flips sold (flip_items not checked this cycle — use flip_items table)

### Meghan-alpha
- 8,648 cycles in 24h, ALL delivered (telegram_message_id populated)
- Content is idle boilerplate: "no actionable intel, fleet nominal"
- Zero sub-agent intel in successbrian_os.outbox for >24h
- Compute burn: ~8.6K messages/hr for zero decision value

### Oliabo
- CRITICAL: lead_scraper.oliabo_leads last entry Aug 30 08:08 (26+ hours dormant)
- people_unified.people ingesting 63K new records in 24h
- 5 city gateways RUNNING but producing zero lead_scraper output
- Active pipeline is public.lead (pipeline='oliabo_<city>'), NOT lead_scraper.oliabo_leads

### Disk/Memory
- Root 84% used (291G free). anything-llm = 207G
- Memory 21G/90G used, 68G cache, swap 19G/201G
- No memory pressure

### PostgreSQL
- 20 INSERT workers active on people_unified
- 63K new people ingested in 24h
- deal_pipeline table in ecosystem_central.public (NOT dealsdesk DB)

### Redis Queue
- 10 items queued, all from meghan-alpha
- Outbox 100% delivered (zero pending telegram_message_id IS NULL)

## Questions Pushed to Brian
1. **Disk**: Archive anything-llm old workspaces or review first? (priority 3)
2. **Oliabo stalled**: Diagnose + restart pipeline, or pause city scouts and pivot resources? (priority 3)

## Schema Notes
- `dealsdesk` database does NOT exist — confirmed by `psql -d dealsdesk` failure
- `ecosystem_central.public.deal_pipeline` is the correct table (status enum, not stage)
- `lead_scraper.oliabo_leads` schema confirmed (npi_number, taxonomy, city defaults to 'atlanta')
