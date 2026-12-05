# YouTube Pipeline Architecture — Data Locations

## Summary

YouTube enrichment data does **not** live on Node Zero. It spans two databases on K11-Alpha (the PostgreSQL primary).

## Database Mapping

| Component | Database | Table(s) | Current State |
|-----------|----------|----------|---------------|
| Channel tracking | `ecosystem_central` | `youtube_channels`, `youtube_videos` | 4 tracked channels (@racerz, @modernmining, @networkchuck, @manoloremiddi); 4 videos with metadata, transcripts, relevance scores |
| Content intelligence | `ecosystem_central` | `content_intelligence` | 10 actionable insights (hardware flipping, AI appliance strategy, GPU bandwidth, MoE models, etc.) |
| Comment leads | `people_unified` | `people.people` (source=`youtube_%`) | **68,051 leads** from 150+ channels via daemon |
| Maigret enrichment | `lead_scraper` | `oliabo_leads` | Pipeline routing for handle-based social discovery (status=`pending_maigret`, msv_status=`skip`) |

## Node Zero's Actual Role

- **IP:** `100.118.196.66` (Tailscale)
- **Services:** A2A hub (port 18087), n8n, SearXNG (port 8888)
- **Specs:** VPS, 15GB RAM (9GB avail), no GPU
- **Does NOT store:** YouTube channels, videos, content_intelligence, or comment leads

The `precision-3620` node has a workload sourced from "Node-Zero" for `commerce_scrapers` (eBay, Craigslist, deal analyzers) — this is separate from YouTube.

## Pipeline Flow

```
youtube_daemon.py (150 channels, cron every 5 min on K11-Alpha)
    → scrapes commenter handles
    → inserts into people_unified.people (source=youtube_<channel>, tags={pending_maigret, youtube_commenter})
    → maigret_enricher.py picks up pending_maigret leads
    → enriches social profiles
    → updates lead_scraper.oliabo_leads with social_data
```

Separate content intelligence pipeline:
```
youtube_channels/videos in ecosystem_central (seeded manually or via sync)
    → content analysis (likely via LLM)
    → content_intelligence table populated with findings
    → actionable insights for hardware flipping, AI appliance, etc.
```

## Cron / Daemon Details

| Job | Schedule | Script | Location |
|-----|----------|--------|----------|
| YouTube supervisor | `*/5 * * * *` | `/home/agents/workspace/scripts/youtube_supervisor.sh` | Runs on K11-Alpha |
| YouTube daemon | Continuous (restarted by supervisor) | `/home/agents/workspace/scripts/youtube_daemon.py` | Runs on K11-Alpha |
| Name resolver | `30 3 * * *` | `searxng_name_resolver.py --convert` | Runs on K11-Alpha |

## Verification Queries

```sql
-- Channel tracking
SELECT * FROM youtube_channels;

-- Video metadata
SELECT * FROM youtube_videos;

-- Content intelligence (actionable insights)
SELECT * FROM content_intelligence;

-- Comment leads count
SELECT count(*) FROM people.people WHERE source ILIKE 'youtube_%';

-- Maigret pipeline
SELECT status, count(*) FROM lead_scraper.oliabo_leads WHERE source ILIKE 'youtube_%' GROUP BY status;
```