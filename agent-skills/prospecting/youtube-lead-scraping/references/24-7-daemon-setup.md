# 24/7 YouTube + Maigret Daemon Setup

## Starting Both Daemons

```bash
# YouTube scraper (continuous comment collection)
/home/successbrian/.hermes/profiles/altair/scripts/youtube_daemon.py &

# Maigret enricher (continuous username enrichment)
python3 /home/successbrian/.hermes/profiles/altair/scripts/maigret_enricher.py &
```

## Verifying They're Running

```bash
ps aux | grep -E "youtube_daemon|maigret_enricher" | grep -v grep
```

## DB Flow

```
YouTube Daemon -> lead_scraper.oliabo_leads (status='pending_maigret', msv_status='skip')
    -> Maigret Daemon picks up -> social_data populated -> enriched or no_contact_found
```

## Checking Progress

```sql
-- How many pending?
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status = 'pending_maigret';

-- How many enriched?
SELECT source, COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE enriched_by = 'maigret_enricher' GROUP BY source;

-- What social platforms found?
SELECT social_data->>'has_instagram' AS ig, COUNT(*) 
FROM lead_scraper.oliabo_leads 
WHERE enriched_by = 'maigret_enricher' 
GROUP BY social_data->>'has_instagram';
```

## Daemon Behavior

| Setting | YouTube Daemon | Maigret Daemon |
|---------|---------------|----------------|
| Cycle | Full channel scan every 15 min | Continual, 30s idle when no work |
| Rate limit | 1.5 req/sec | 1.5 req/sec |
| Batch | 3 videos x 100 comments per channel | 5 handles per maigret batch |
| Dedup | ON CONFLICT DO NOTHING on source_url | DB status filter (pending_maigret only) |
| Output | oliabo_leads table | oliabo_leads table |
