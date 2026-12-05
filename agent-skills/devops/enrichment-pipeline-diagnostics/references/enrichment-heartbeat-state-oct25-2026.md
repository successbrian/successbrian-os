# Enrichment Heartbeat State — Oct 25 2026

## Heartbeat Script Exists — No Active Runner

`/home/agents/workspace/scripts/enrichment-people-heartbeat.py` (v6, dated 2026-10-25) exists and is well-formed, but **nothing is running it**:
- No entry in `successbrian_os.cron_jobs`
- No entry in `successbrian_os.cron_registry`
- No cron job on the system crontab
- No systemd timer

## All Dedicated Enrichment Services Are Dead

All systemd services were checked:
- `enrichment-monolith.service` — not-found, inactive, dead
- `enrichment-worker.service` — not-found, inactive, dead
- `gemini-enrichment.service` — not-found, inactive, dead
- `people-enricher.service` — not-found, inactive, dead
- `people-enricher@1-4.service` — not-found, inactive, dead
- `vera_enricher.service` — not-found, inactive, dead

Only active enrichment-adjacent services:
- `wildcard-worker@1` through `wildcard-worker@12` — loaded, active, running
- `wildcard-worker@BBB.service` — loaded, active, running
- `wildcard-worker@pricing.service` — loaded, active, running
- `health-api.service` — loaded, active, running (People Enricher Health API)

## Backup Service Files Exist (Inactive)

In `/etc/systemd/system/_scraping-disabled-backup/`:
- `people-enricher@.service` (template)
- `enrichment-monolith.service`
- `enrichment-worker.service`
- `gemini-enrichment.service`
- `vera_enricher.service`
- `msv-enrich-tracker.service` + `.timer`
- `enrichment-service-monitor.service` + `.timer`

These are archived copies. To restore any, copy from backup dir and `systemctl daemon-reload`.

## Active Timer Services (Not Enrichment-Specific)

- `refill-enrichment-queue.timer` — fires every 15 min, runs `refill_enrichment_queue.py`
- `zoom-overnight-enrich.timer` — fires daily at 03:00

## Enrichment-Heartbeat Script Details

`enrichment-people-heartbeat.py` v6 uses:
- DB: `ecosystem_central` (not `people_unified`)
- Table: `public.people_people` (35 rows)
- LLM routing: V4Pro if available, else Ollama `qwen2.5:7b` at `127.0.0.1:11434/v1/chat/completions`
- External sources: Holehe (`people_emails`), MSV scraper (`msv_results`)
- Policy: NEVER fabricate phone/email. Only use verified sources.
- Writes to: `successbrian_os.enrichment_throughput_history`

## Ollama qwen2.5:7b Refuses Phone Fabrication

Tested Oct 25 2026: given name + email + occupation, the model returned "UNKNOWN" for all 10 records tested. The model's safety guardrails actively refuse to generate contact data for named individuals. **LLM-based contact enrichment is non-viable.**

## V4Pro Balance

Oct 25 12:17 CDT: `available=false, usd=-0.06`. DeepSeek V4 Pro rental is not available.

## People Table State

`ecosystem_central.public.people_people`: 35 records, 30 have email, 35 have occupation, 4 have phone (11.4% complete), 28 missing phone. 5 zero-complete (David, Bobbie, Lidy, Meghan, Darius Balaoing) are hot Rolodex/family — need manual input.
