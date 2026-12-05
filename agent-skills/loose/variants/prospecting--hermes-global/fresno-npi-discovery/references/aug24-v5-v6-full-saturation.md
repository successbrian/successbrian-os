# Aug 24 v5/v6 NPI Full Saturation — Fresno Metro

## Summary

As of August 24, 2026, the NPI Registry API is **fully exhausted** for Fresno metro discovery. Both core and edge taxonomies return 100% duplicate rates. NPI discovery yields **0 new leads** and must pivot to alternative sources.

## Cycle Results

### v5 Cycle (Aug 24, 2026)
- **63 fresh edge taxonomy descriptions** x 6 cities = 378 queries
- **796 providers fetched** (most taxonomies return 0-50 results)
- **7 new leads** inserted (99.1% dup rate)
- Parallel execution: 8 workers, completed in 17.9s
- Used 127.0.0.1 TCP with memory_writer role for reports; successbrian for people_unified inserts

### v6 Cycle (Aug 24, 2026)
- **102 edge taxonomy descriptions** x 6 cities = 612 queries
- **5,341 providers fetched**
- **0 new leads** (100% dup rate)
- All taxonomy descriptions tested. Parallel execution: 8 workers, ~20s.

## Saturation Trend

| Cycle | Taxonomies | Fetched | New | Dup Rate |
|-------|-----------|---------|-----|----------|
| Aug 22 (edge batch) | 78 | ~16,100 | 1,913 | 82.7% |
| Aug 24 v4 | 78 | 4,072 | 64 | 98.5% |
| Aug 24 v5 | 63 | 796 | 7 | 99.1% |
| Aug 24 v6 | 102 | 5,341 | 0 | 100% |

The decline from 1,913 -> 64 -> 7 -> 0 over successive cycles is conclusive: the Fresno metro NPI pool (~110,000 providers) is fully mapped.

## Key Pivot Decision

NPI Registry API yields 0 new for Fresno metro. Primary alternative sources:
1. **Healthgrades provider profiles** (Aug 25, 2026 update — PRIMARY). Individual provider pages serve static HTML with JSON-LD. Directory listing pages are 2.2MB JS shells (0 extractable URLs). Use web_search TOOL to find profile URLs, then curl individual pages. See `references/healthgrades-profile-crawling-aug25-2026.md`.
2. ~~Psychology Today therapist directory — BLOCKED (403 Forbidden on all pages as of Aug 25, 2026). Previously listed as working; re-test failed.~~ See `references/aug24-psychology-today-discovery.md` for the 403 correction.
3. Direct business page curl (yoga studios, health coaches, wellness centers)
4. MLM consultant enrichment (via Instagram API -- partially blocked)

## PostgreSQL Connection Notes
- Use TCP (-h 127.0.0.1 -p 5432) not socket for reliability (transient socket failures observed)
- successbrian role for people_unified inserts; memory_writer for agent_reports
- Dedup via name+city+state fingerprints (378,355 loaded in 3 queries)

## A2A Hub Status
- Reachable: http://100.118.196.66:18087 -- message/send returns {"sent": true, "delivery": "queue"}
- File-based delivery: write payload to /tmp script, execute with python3 /tmp/script.py
- agent_reports table: primary reporting via memory_writer on TCP
