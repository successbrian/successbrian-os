# That's Them Slow Scraper — Aug 31, 2026 Operational Follow-up

Follow-up to `thatsthem-slow-scraper-ops-aug30.md`. **The process was restarted**
between Aug 30 and Aug 31 — PID changed from 45385 (Aug 29/30) to 37681. The
watchdog restart path (`--immediate` → nohup) fired at some point overnight.

## Process State

| Field | Value |
|-------|-------|
| PID | 37681 (parent shell 37669) |
| Started | Mon Aug 31 02:06:42 2026 |
| Elapsed at check | ~7h 58m |
| Mode | `--immediate` ("Zero mode" label — stale, applies to both nodes now) |
| Sleep cycles | every 60s, no gaps, last tick 10:03:23 |
| Status | ✅ RUNNING, healthy — no restart needed |

**Log file**: `/home/successbrian/thatsthem_alpha.log` (12 KB, mtime within 60s).

Alive and healthy, cycling every 60s. Genuinely idle — queue drained (0 pending).

## DB State (people_unified)

Independently verified pending count with the exact scraper query: **0** — the
scraper is correct to be idle.

Source-count breakdown:

| Metric | Count |
|--------|-------|
| total `tracey_biller:*` leads | 19,142 |
| already scraped (`thatsthem_scraped`) | 16,962 |
| still missing email | 12,213 |
| pending phone-only (name + phone + no-email + unscraped) | 0 |

Backlog consumed: 11,711 scraped (Aug 20) → 16,962 (Aug 31), ~5,250 more records
processed. Still **0 emails found** overall — the 403 / multi-writer JSONB
contamination issues documented in aug30 remain unresolved. The ~2,180 un-scraped
leads don't meet the phone-only criteria (missing a phone or missing a name), so
That's Them reverse-lookup cannot process them.

## DB connection (Alpha slow scraper — corrected)

The Alpha `thatsthem_slow_scraper.py` connects **locally via TCP**, not Unix socket
and not Tailscale:

```python
DB_NAME = "people_unified"
DB_USER = "memory_writer"
DB_HOST = "127.0.0.1"
```

Independently verify pending count with (no `sudo`, no password prompt — auth via
`.pgpass` / trust on Alpha):

```bash
psql -h 127.0.0.1 -U memory_writer -d people_unified -t --csv -c "SELECT COUNT(*) ..."
```

This is the Alpha path (memory_writer over 127.0.0.1). The prior `sudo -u postgres
psql -d people_unified` (Unix socket) note in the idle-verification reference is
the wrong path for Alpha — `memory_writer` over TCP is what actually works.

## Watchdog verdict

No restart needed. Scraper healthy and idle. Nothing to do unless Brian wants to
widen intake — the 12,213 no-email leads need name/phone enrichment first (or a
second source category pointed at the scraper).

## Restart Command (if down)

```bash
nohup python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
```
