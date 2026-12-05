# Fresno Metro Lead Quality Assessment (Jul 25, 2026)

## Email Detection Pattern

When querying `lead_scraper.oliabo_leads`, the `email` column contains mixed data:

| Data Type | Pattern | Example | Valid for Outreach? |
|-----------|---------|---------|---------------------|
| Genuine emails | `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}` | `pbafuma53366@direct.garnethealth.org` | ⚠️ Institutional only |
| Phone numbers in email field | `^[0-9-]+$` | `559-228-6600` | ❌ Data error |
| Image placeholders | `img.*@2x.png` | `imgUpdateBrowser@2x.png` | ❌ Scraper error |
| DuckDuckGo artifacts | `error-lite@duckduckgo.com` | Generic errors | ❌ Noise |

## SQL to Identify Genuine Emails

```sql
-- Count leads with actual email addresses
SELECT 
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '' AND email ~ '@[a-zA-Z0-9]') as genuine_email,
    COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
FROM lead_scraper.oliabo_leads 
WHERE LOWER(city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford');
```

## Phone-Based Outreach Strategy

For Fresno metro (Jul 25, 2026):
- **4,776 leads with verified phones** - Primary outreach channel
- Area codes: 559 (Fresno), 209 (nearby CA regions)
- Sources: `npi_fresno_metro` (high-value), `people_unified_fresno_highscore`
- Suggested script: Call for "Dream Big Fresno wellness networking event - Aug 15"

## Quality Score Distribution (Jul 25, 2026)

| Score | Count | Interpretation |
|-------|-------|----------------|
| 80 | 60 | people_unified Fresno highscore imports |
| 60 | 8 | search_discovery finds |
| 55 | 503 | fresno_search (phone-based) |
| 50 | 2,289 | npi_fresno_metro |
| 45 | 579 | lower-confidence sources |
| 30-40 | 25,000+ | NPI bulk inserts |

## Cross-City Contamination Sources

| Source | Count | Nature |
|--------|-------|--------|
| `npi_fresno_chicago` | 2,328 | Chicago scout misrouted to CA |
| `npi_atlanta_discovery` | 544 | Atlanta scout misrouted to CA |
| `nashville_search` | 705 | Nashville scout misrouted to CA |
| `atlanta_search` | 33 | Atlanta scout CA contamination |

## Recommended Next Actions

1. **Phone outreach** to 4,776 verified phone leads (559/209 area codes)
2. **Enrichment pipeline** to convert phone-only to email-ready
3. **Business directory scrape** for independent consultants (Norwex, Arbonne, etc.)
4. **Event monitoring** - Check Fresno Craigslist for wellness events seeking vendors/participants