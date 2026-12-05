# Scraper Quality Monitor Pattern

Built 2026-06-22 to detect junk data and Cloudflare challenges in the scraping pipeline.

## Purpose
Monitor data quality during scraping — junk detection, challenge detection, cleanup.

## Key Metrics
- quality_ratio: proportion of valid records to total
- challenge_count: Cloudflare blocks detected
- cleanup_candidates: records marked for deletion

## Production Output (2026-06-22)
- quality_ratio: 1.0 (100% valid)
- challenges: 0
- cleanup: 1,196 records with empty/only-occupation fields

## Patterns Detected
1. Scraper runs producing empty fields → flag for cleanup
2. Cloudflare challenge pages → halt and rotate IP/user-agent
3. Duplicate records → deduplicate before insert
4. Incomplete profiles → require minimum fields before insert

## Integration
- Should run before training data export
- Feeds into daily intel for trend analysis
- Pauses scrapers when challenges > threshold

## Usage
```bash
python3 ~/.hermes/profiles/altair/scripts/scraper_quality_monitor.py
```

## Extension for Gamma
When Gamma comes online, the monitor should check:
- MSV enrichment quality (people.tasks msv_enrich status)
- Holehe verification rates
- Instagram scraper success rates