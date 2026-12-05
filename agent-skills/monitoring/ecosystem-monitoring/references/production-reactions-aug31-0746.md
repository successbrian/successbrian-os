# Production-Reaction Engine Run — 2026-08-31 07:46 CDT

## Pre-flight ground truth vs. alert output

| Alert | Alert Value | Ground Truth | Status |
|---|---|---|---|
| `leads_produced_hour` | 0 | 1,414/h in `public.lead` | STALE — fires on wrong table |
| `leads_with_email_hour` | 0 | 0 enriched (all "prospect") | REAL — enrichment dead |
| `msv_lookup_throughput` | 316 | 352/h via `people.people` | METRIC MISMATCH — wrong pipeline |
| `revenue_*` | 0 | 0 sold, 0 velocity events | REAL — escalated |
| `personal_signups_*` | 0 | 0 enrolled, 0 in progress | REAL — outreach never opened |

## Key findings

**`leads_produced_hour` = STALE.** `lead_scraper.oliabo_leads` has been dormant since Aug 29 16:46, but `public.lead` (pipeline=oliabo_atlanta) is actively producing 1,414/24h. The `check_oliabo_scrapers()` function queries `lead_scraper.oliabo_leads` — the wrong table. Alert fires on the dormant scout table while the primary ingestion table is healthy.

**`leads_with_email_hour` = REAL.** 1,414 fresh prospects in `public.lead`, all status=prospect, 0 enriched, 0 with email. Vera IS running (PID 16243) but email extraction is not completing. Vera has fallback_providers chain (kilocode) working — main DeepSeek likely balance-killed again.

**`msv_lookup_throughput` = METRIC MISMATCH.** Alert measures old `msv_scraper.py` → `public.msv_results` path. All 12 msv-scraper-*.log files are 0 bytes since Aug 29. Actual MSV enrichment through `people.people.msv_date` shows 352 new/hour, 7,265/24h — healthy. No restart attempted.

**Revenue = REAL stagnation.** `flip_items` = 0 rows. `deal_pipeline` graded=2502, scrapped=5042, sold=0. `velocity_events` 0 in 7 days. `check_revenue_pipeline()` printed "graded: 2502, scrapped: 5042, sold: 0" — the same stale string from the 04:24 incident. The script was NOT patched.

**Oliabo signups = REAL stagnation.** 634,027 leads with email exist in `lead_scraper.oliabo_leads`. 0 enrolled, 0 in progress. Outreach gate never opened. 265 verified leads real but zero emails sent.

## Permission map used this run

| Role | DB | Used for |
|---|---|---|
| `successbrian` | people_unified | `public.lead` (pipeline/lead count) |
| `successbrian` | people_unified | `people.people.msv_date` (MSV health) |
| `successbrian` | ecosystem_central | `public.flip_items` (revenue reality) |
| `memory_writer` | people_unified | `lead_scraper.oliabo_leads` — permission denied, fell back to successbrian |

## Verification queries

```bash
# Live lead pipeline (primary)
PGPASSWORD=your-password-here psql -w -h 127.0.0.1 -U successbrian -d people_unified -c "
SELECT pipeline, count(*), 
       count(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
       count(*) FILTER (WHERE status='enriched') as enriched,
       max(created_at) as newest
FROM public.lead WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY pipeline;"

# MSV enrichment (correct path)
PGPASSWORD=your-password-here psql -w -h 127.0.0.1 -U successbrian -d people_unified -c "
SELECT count(*) FILTER (WHERE msv_date > NOW() - INTERVAL '1 hour') as msv_1h,
       count(*) FILTER (WHERE msv_date > NOW() - INTERVAL '24 hours') as msv_24h,
       max(msv_date) as newest
FROM people.people WHERE msv_date IS NOT NULL;"

# Revenue reality
PGPASSWORD=your-password-here psql -w -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT count(*) as flip_total, count(*) FILTER (WHERE flip_status='sold') as sold_total,
       count(*) FILTER (WHERE sold_at > NOW() - INTERVAL '24 hours') as sold_24h
FROM public.flip_items;
SELECT count(*) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '7 days';"

# MSV worker logs (true liveness)
find /home/people_enricher/logs/msv-scraper-*.log -mmin -30 | wc -l
```

## Conclusions

1. **`production_reactions.py` was NOT patched after the 04:24 incident.** Pitfalls G and H are new — the same root problems persist.
2. **Two Pitfall G / H hybrids**: revenue hardcoded string (still unfixed) AND msv_lookup metric targeting wrong pipeline (new variant).
3. **vera_enricher.vera_throughput** = 0 — Vera is running but not enriching. Known pattern: DeepSeek balance killswitch. Vera's fallback_providers chain (kilocode) works but the PRIMARY DeepSeek path is dead.
4. **Personal signups pipeline completely dead** — outreach never started. Not a technical failure, it's a workflow gap. 634K leads with email exist, the pipeline is built, but nobody is sending outreach.
