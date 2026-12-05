# Quickstart for New City Scouts

## 1. Setup Required

Before you can do anything, Brian needs to provide:
- A Gmail address + app password for your city
- An event date + location
- A city name (chicago, nashville, atlanta, etc.)

## 2. Your Lead Sources

Each city has slightly different sources based on what's available locally:

| Source | Chicago | Nashville | Atlanta | How It Works |
|--------|---------|-----------|---------|-------------|
| Frazer CMS funeral homes | ✅ Brady-Gill | ❌ None found | ✅ One found | Scrape funeral home sitemaps for obituary names |
| Newspaper sitemaps | ❌ | ✅ Tennessean (10K) | ❌ | Legacy.com newspaper-specific sitemaps |
| NPI Providers | ✅ | ✅ | ✅ | Licensed healthcare providers from NPI registry |
| Guestbook API | ⏳ | ⏳ | ⏳ | Legacy.com tribute writers (needs older obits) |
| Church directories | ✅ | ✅ | ✅ | CLC Lutheran, ELCA directories |
| FEC Campaign Finance | ✅ | ✅ | ✅ | Downloadable donor data by state |

## 3. Tag Your Leads

Every lead you insert MUST be tagged with your city so you don't use another scout's leads:

```sql
-- Frazer CMS leads → tag source
source = 'frazer_cms_funeral_chicago'

-- NPI providers → tag source
source = 'npi_individual_chicago'

-- Guestbook → tag source  
source = 'legacy_guestbook_chicago'
```

**Query your own leads only:**
```sql
WHERE source LIKE '%chicago%' OR metadata->>'city' = 'chicago'
```

## 4. Quality Scoring

Score every lead you find using this algorithm:

```python
score = 0
# Location (40pts max)
if city is your target area: score += 40
elif state matches: score += 20
elif location known: score += 5
else: score -= 10

# Health keywords (30pts max)
if notes contain health/wellness/nutrition: score += min(30, matches * 10)

# Socials (20pts max)
if social profile exists: score += 10
if followers > 1000: score += 10

# Enrichment (10pts)
if msv has completed: score += 10
```

## 5. Sending (250/day)

Once you have 3,000+ scored leads with emails:
- Send window: 6am → 1pm
- Pace: ~1 email per ~2 minutes
- Use your city's Gmail
- Include tracking pixel: `http://successbrianvps.com:7777/{city}?open={MMDD}{email_id}`
- Never re-invite someone already contacted

## 6. Infrastructure

Your tools run on Foxtrot4 (development) and can be deployed to Mantis boxes (production).

Access pattern: `ssh foxtrot4@foxtrot4.tail957751.ts.net`
Your scripts: `~/scraping-tools/scripts/{city}/`

## 7. Communication

- Heartbeat on A2A hub every 30s
- Report to Brian via A2A or direct message
- Check in with Lead Lead Scout (Oliabo Edina) hourly during send windows
