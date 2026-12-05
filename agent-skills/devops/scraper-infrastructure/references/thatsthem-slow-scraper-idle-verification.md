# That's Them Slow Scraper — Pending Query, Idle-vs-Crash Verification, Marker Semantics

Supersedes the older debug snippets in `thatsthem-slow-scraper.md` that use
`extra_data->>'thatsthem_scraped' = 'true'` — those match NOTHING (see below).

## Marker semantics: `thatsthem_scraped` is a TIMESTAMP string, not boolean

The slow scraper records completion by writing an ISO8601 timestamp into
`people.people.extra_data`:

```json
{ "...": "...", "thatsthem_scraped": "2026-08-13T08:34:45.357755" }
```

There is no boolean `true`, and no separate `thatsthem_date` / `thatsthem_result`
field on the records the live script (`tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py`)
writes. So:

- ✅ `extra_data::text LIKE '%thatsthem_scraped%'` — robust (what the live pending query uses)
- ✅ `extra_data ? 'thatsthem_scraped'` — jsonb key-existence, also robust
- ❌ `extra_data->>'thatsthem_scraped' = 'true'` — matches NOTHING

## Current pending query (exact, from the live script)

```sql
SELECT COUNT(*) FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
  AND p.primary_email IS NULL
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
  AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
  AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%thatsthem_scraped%')
```

The source set is HARDCODED to the three tracey_biller campaigns. New sources
are NOT picked up until this list is edited in the script.

## "No pending leads" = genuinely idle, not crashed (observed Aug 20, 2026)

The scraper logs `No pending leads found. Sleeping 60s...` every cycle once its
backlog is drained. Before assuming a bug, run the source-count breakdown:

```sql
SELECT
  COUNT(*) AS total,
  COUNT(*) FILTER (WHERE primary_email IS NULL AND first_name IS NOT NULL AND last_name IS NOT NULL
                   AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)) AS eligible,
  COUNT(*) FILTER (WHERE primary_email IS NULL AND first_name IS NOT NULL AND last_name IS NOT NULL
                   AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
                   AND extra_data::text LIKE '%thatsthem_scraped%') AS already_scraped
FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers');
```

If `eligible == already_scraped`, the daemon finished its backlog and is correctly
idle (polling for new arrivals). Observed Aug 20: 19,142 total → 11,711 eligible →
11,711 already scraped (timestamps spanning Jun 22 → Aug 13).

## `--immediate` "Zero mode" label is stale

`thatsthem_slow_scraper.py --immediate` logs `"Zero mode — starting immediately"`,
but `--immediate` now applies to BOTH Alpha and Zero (separate public IPs, no
60-min stagger). Seeing "Zero mode" in `/home/successbrian/thatsthem_alpha.log`
is CORRECT, not a misconfiguration — the script's own help text just predates
the no-stagger decision.

## Watchdog verification recipe

```bash
# Running + PID
pgrep -af thatsthem_slow_scraper

# Uptime + health (start time, elapsed, cpu/mem)
ps -o pid,lstart,etime,%cpu,%mem,rss -p <PID>

# Log freshness — mtime within ~60s proves the poll loop is alive
stat -c 'size=%s bytes  mtime=%y' /home/successbrian/thatsthem_alpha.log
head -5 /home/successbrian/thatsthem_alpha.log   # start/mode
tail -15 /home/successbrian/thatsthem_alpha.log  # current cycle
```

## DB note

The scraper reads/writes `people_unified` (`people.people`, `people.phones`,
`people.personal_connections`), NOT `llm_trainer`. Verify with:
`sudo -u postgres psql -d people_unified ...` (local Unix socket).
