# Operational status + Amazon cross-link note — 2026-09-12

## PicClick is built but NOT scheduled

The two production scripts exist and were verified once (44 listings inserted
2026-09-11 01:10, 28 sellers blacklisted, 5 auto-skipped as dropdown-scam). But they
are **not on any cron/systemd/`jobs.json` schedule** — `source='picclick'` had 0 rows in
the last 24h as of 2026-09-12. It was a one-shot manual run, not a standing fallback.

To make PicClick the eBay-drought workhorse Brian intends it to be, two things are
still missing:

1. **A schedule** — run `picclick_component_scraper.py` on cron during the 12:00-00:00
   PT window (when the eBay Browse API is dead), not manually.
2. **A fallback call-path** — the eBay scrapers currently sleep/exit on 429/2001 instead
   of falling through to PicClick. Wire `picclick` as the catch-block source in the eBay
   scrape functions so quota exhaustion pivots to the mirror automatically.

## Amazon cross-links — do NOT treat as free win

PicClick detail pages cross-link to Amazon and other marketplaces, but PicClick does NOT
reliably expose the Amazon price — you'd follow the link out and hit Amazon's own bot
wall (more aggressive than eBay: device fingerprinting + behavioral signals).

Current Amazon scraping state:
- `/home/successbrian/scripts/amazon_renewed_scraper.py` is a PLACEHOLDER (logs
  "placeholder", returns 0).
- An Oxylabs Amazon search/product scraper tool exists in `crewai_tools` but no API key
  is configured.

Amazon scraping is a separate project requiring Playwright + throttling + likely a
residential proxy. Do NOT scope it as part of the PicClick fallback.
