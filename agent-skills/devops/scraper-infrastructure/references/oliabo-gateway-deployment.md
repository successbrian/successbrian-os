---
title: Oliabo Gateway Deployment & Fresno Pipeline Stall
date: 2026-07-19
session: altair-deepnight
tags: [oliabo, fresno, leads-pipeline, gateway-deployment, systemd]
---

# Oliabo Gateway Deployment & Fresno Pipeline Stall (Jul 19, 2026)

## Finding: Fresno Lead Count NOT Growing Per Hour

**User asked:** "is the number of people in fresno (even without emails) growing per hour?"

**Answer:** **No.** Pipeline stalled at **scraping stage** — zero growth in `leads_raw` or `people_pool` for Fresno.

## Root Cause: Oliabo Gateways Not Running as Services

| Layer | Status |
|-------|--------|
| SearXNG query pipeline (Jul 15) | 10,863 Fresno results collected, 2,305 queries pending |
| Oliabo gateways (9 agents) | **NOT RUNNING** — only `hermes-gateway-oliabo-edina.service` exists, disabled |
| `leads_raw` / `people_pool` tables | **Zero Fresno records** — data never reached enrichment |

**Root cause:** Oliabo agents were deployed as Hermes profiles but **never enabled as systemd services**. The Jul 15 cron report showed query queue building, but without active gateways, 10K+ results were never scraped → enriched → inserted.

## Oliabo Gateway Deployment State

**Expected gateways (9 total):**
- `hermes-gateway-oliabo-edina.service`
- `hermes-gateway-oliabo-fresno.service`
- `hermes-gateway-oliabo-chicago.service`
- `hermes-gateway-oliabo-dallas.service`
- `hermes-gateway-oliabo-atlanta.service`
- `hermes-gateway-oliabo-phoenix.service`
- `hermes-gateway-oliabo-denver.service`
- `hermes-gateway-oliabo-seattle.service`
- `hermes-gateway-oliabo-minneapolis.service`

**Actual state (Jul 19):**
- Only `hermes-gateway-oliabo-edina.service` exists in `/etc/systemd/system/`
- It is **disabled** (`systemctl is-enabled` → disabled)
- All 8 other gateway service files **do not exist**

## To Resume Fresno Growth

### 1. Enable the existing Edina gateway
```bash
systemctl enable --now hermes-gateway-oliabo-edina.service
systemctl status hermes-gateway-oliabo-edina.service
```

### 2. Create and enable the remaining 8 gateway services
Each needs a service file in `/etc/systemd/system/` with:
- Correct Hermes profile path (`~/.hermes/profiles/oliabo-<city>/`)
- Working directory set to profile root
- Environment variables for DB, SearXNG, A2A hub
- `Restart=always`, `RestartSec=10`

### 3. Verify Vera enricher is consuming `enrichment_queue`
```bash
# Check if vera-enricher service is running
systemctl status vera-enricher.service

# Watch enrichment_queue table
psql -c "SELECT count(*) FROM enrichment_queue WHERE status = 'pending';"
```

### 4. Monitor `people_pool` for Fresno inserts
```sql
SELECT count(*) FROM people_pool WHERE location_city ILIKE '%fresno%';
SELECT count(*) FROM leads_raw WHERE city ILIKE '%fresno%';
```

## Expected Growth Rate (once unblocked)

With 9 gateways running and SearXNG queue at 2,305 pending:
- **Estimated:** ~50-200 Fresno records/hour (depends on query quality, dedup rate)
- **Bottleneck:** SearXNG query throughput → Oliabo scrape rate → Vera enrich rate

## Related Files

- `dealsdesk-ecosystem` skill: `references/three-platform-fleet-strategy.md` (this session's strategic context)
- `infra-ranking-system-design.md` (DealsDesk ranking framework)
- `ecosystem-deepnight-coordination` skill for agent deployment patterns