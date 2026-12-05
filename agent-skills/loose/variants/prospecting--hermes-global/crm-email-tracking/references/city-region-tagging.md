# City/Region Tagging System

Stored in `oliabo_leads.metadata` jsonb column (can't add columns — table owned by postgres).

Tags are set/updated by `~/.hermes/scripts/city-tagger.py` (runs daily at 7am).

## Tag Format

```json
{
  "region": "edina_50mi",
  "country": "US"
}
```

### Region Values

| Tag | Meaning |
|-----|---------|
| `edina_50mi` | Edina + 50-mile radius (primary target for events) |
| `mn_other` | Rest of Minnesota (Duluth, Rochester, St Cloud, etc.) |
| `california`, `texas`, `florida`, etc. | US state |
| `uk`, `canada`, `australia`, etc. | International |
| `unknown` | Cannot determine from available data |

### Country Values

| Tag | Meaning |
|-----|---------|
| `US` | United States |
| `Canada` | Canada |
| `UK` | United Kingdom |
| `AU` | Australia |
| `DE` | Germany |
| etc. | ISO country code |

## How It Determines Region

The tagger runs multiple SQL UPDATE queries in priority order:

1. **Edina 50-mile radius** — Exact match on city name against a curated list of ~70 MN metro cities
2. **MN other** — Known MN cities outside the metro + "Minnesota" in city name
3. **Canada** — Province names (Alberta, Ontario, etc.)
4. **International** — Country names (UK, Australia, Germany, etc.)
5. **US states (abbreviation)** — Parenthetical state codes like `(ca)`, `(ny)`, `(tx)` in city field
6. **US states (full name)** — Full state names in city field
7. **Backfill** — Any record with a region but no country gets `country="US"`

## Deceased Guard

The tagger EXCLUDES records where:
- `status = 'deceased'`
- `source LIKE '%obituary_deceased%'`

## Usage in Queries

```sql
-- Get all Edina-area leads
SELECT * FROM lead_scraper.oliabo_leads 
WHERE metadata->>'region' = 'edina_50mi';

-- Get all US leads
SELECT * FROM lead_scraper.oliabo_leads 
WHERE metadata->>'country' = 'US';

-- Region breakdown
SELECT metadata->>'region' as region, COUNT(*) 
FROM lead_scraper.oliabo_leads
GROUP BY region ORDER BY COUNT(*) DESC;

-- Country breakdown
SELECT metadata->>'country' as country, COUNT(*) 
FROM lead_scraper.oliabo_leads
GROUP BY country ORDER BY COUNT(*) DESC;
```

## When It Runs

`oliabo-city-tagger` cron: daily at 7am (script: `~/.hermes/scripts/city-tagger.py`)

This is before the 8am Legacy.com obituary scrape, so new obituaries get tagged the same day they're scraped.

## Current Totals (as of June 10, 2026)

| Region | Count |
|--------|-------|
| edina_50mi | ~8,620 |
| mn_other | ~511 |
| Various US states | ~73 |
| Unknown (no city data) | ~18,826 |

Most "unknown" leads have no city field at all — they're from sources that only collected names.
