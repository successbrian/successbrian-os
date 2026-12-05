# Lead Pipeline Flow — SuccessBrian OS

## Pipeline Stages

1. **SCOUTING** — SearXNG on Zero (100.118.196.66:8888) executes search queries from `leads_db.public.searxng_queue`. Scouts submit queries. Results → `raw_intel`.
2. **ENRICHMENT QUEUE** — Raw intel items get queued in `leads_db.public.enrichment_queue` (references searxng_queue.id via foreign key). Status: pending → processing → enriched → failed.
3. **ENRICHMENT WORKERS** — Vera + enrichment workers on Gamma process the queue. Scrape contact details, verify emails/phones, produce `profile_data` JSON.
4. **LEADS_ENRICHED** — Enriched data lands in `leads_db.public.leads_enriched` (342K records).
5. **CAMPAIGN** — Leads organized into `leads_db.public.campaign_leads` by campaign.
6. **N8N ORCHESTRATION** — On Zero, N8N workflows move data between stages: queue → enrich → verify → campaign.

## Database Tables

### leads_db (100.118.53.47:5432, user gamma_fleet)

| Table | Records | Purpose |
|-------|---------|---------|
| searxng_queue | ~13 pending | Search jobs (query, status, priority, campaign) |
| enrichment_queue | 0 pending | Jobs waiting for enrichment (references searxng_queue) |
| leads_enriched | 342,384 | Enriched leads with profile_data |
| leads_raw | 163,928 | Raw scraped leads |
| campaign_leads | — | Organized by campaign |
| oliabo_scout_leads | 1,859 | Oliabo-specific leads |

### people_unified (Alpha, /var/run/postgresql, user successbrian)

| Table | Records | Purpose |
|-------|---------|---------|
| people.people | 1,772,784 | Person records |
| people.emails | 1,248,460 | Email addresses |
| people.phones | 3,056,001 | Phone numbers |
| people.addresses | 1,054,605 | Physical addresses |
| people.mlm_affiliations | — | MLM company ties |

## Bottleneck Diagnosis

**SearXNG queue growing → check:**
- SearXNG on Zero alive? `curl http://100.118.196.66:8888/health`
- N8N consumers running on Zero? N8N dispatches from searxng_queue
- Gamma-side workers consuming? `pgrep -f 'searxng_queue'`

**Enrichment queue growing → check:**
- Vera/enrichers alive on Gamma? `pgrep -f 'vera\|enrich'`
- DeepSeek API credits? If depleted, failover to OpenRouter
- Workers restart: `systemctl restart enrichment-worker`

**N8N stalled →**
- N8N is on Zero, not Gamma. Gamma Pilot CANNOT restart it.
- Alert Meghan-Alpha via A2A: "N8N pipeline appears stalled. SearXNG queue: N pending."
- Fallback: Gamma workers can process enrichment directly

## Gamma's Role

- Runs enrichment workers and SearXNG queue consumers
- CPU inference for matching/scoring via local models (DeepSeek R1 12B)
- 64-core Epyc, 125GB RAM — batch processing at scale
- All processed data moved to Alpha by MA1/MA2
- Gamma is processing engine, Alpha is permanent home
