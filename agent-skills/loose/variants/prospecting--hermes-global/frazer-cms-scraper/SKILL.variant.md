---
name: frazer-cms-scraper
description: "Scrape Frazer CMS funeral home obituary sitemaps — thousands of funeral homes nationwide use this platform, each exposing 5K-10K obituaries via predictable XML sitemaps. Gill Brothers (Edina, MN) confirmed 5,873 obits in minutes."
version: 1.0.0
author: Oliabo Edina Agent / SuccessBrianOS
tags: [frazer-cms, funeral-homes, obituaries, sitemaps, scraping, argos]
---

# Frazer CMS Funeral Home Scraper

## When to Use

You want to bulk-scrape obituaries from funeral homes that use **Frazer CMS** (also known as the Argos platform). These are identifiable by `class="Argos"` in the HTML and predictable sitemap URLs at `/obituaries-sitemap/{N}.xml.gz`. Each Frazer-powered funeral home typically has 5K-10K obituaries spanning 5-10 years.

**Scope: NATIONWIDE, not just MN.** Frazer CMS powers thousands of funeral homes across all 50 states. Load everything into the shared DB — the city-tagger and MSV pipeline handle geographic filtering downstream. Never limit to one state during scrape; scrape nationwide and let the enrichment layer sort it out.

## How Frazer CMS Works

Frazer CMS is a funeral home website platform used by thousands of homes across the US. It generates a standard sitemap structure:

```
https://[funeral-home]/sitemap.xml
  → sitemap index file containing:
  https://[funeral-home]/obituaries-sitemap/1.xml.gz
  https://[funeral-home]/obituaries-sitemap/2.xml.gz
  ...up to N sitemaps
```

**Key quirks:**
- `.xml.gz` files are NOT actually gzip — they're plain XML despite the extension. Use direct `read().decode()`, not `gzip.decompress()`.
- Each sitemap contains ~872-1,000 obituary entries
- Sitemaps are roughly chronological by obId (newer obits in higher-numbered sitemaps)
- No rate limiting observed on sitemap endpoints
- Gill Brothers (Edina, MN) confirmed: 6 sitemaps, 5,872 obituaries spanning 2018-2026

## Discovery: Finding Frazer CMS Homes

### Signature Check

Check a funeral home URL for Frazer CMS:
```python
def is_frazer_cms(url):
    """Check if a funeral home uses Frazer CMS."""
    html = fetch(url)
    return 'class="Argos"' in html or '/obituaries-sitemap/' in html
```

### Discovery Strategy (Nationwide)

Frazer CMS has no public directory, so discovery is bottom-up:

1. **SearXNG queries** — search for `"obituaries-sitemap" "sitemap.xml"` and `"class=\"Argos\"" funeral`. These return domains with Frazer signatures. Each hit is a new Frazer home to add to the scrape list.

2. **Sharing networks** — Funeral home chains (e.g. Dignity Memorial/SCI, Carriage Services, Foundation Partners) often standardize on one CMS across all locations. If you find one Frazer home in a chain, the whole chain is Frazer.

3. **Seed list expansion** — Start with MN homes, then expand region by region. For each confirmed Frazer home, check its "locations" or "our funeral homes" page for sister branches.

4. **Reverse DNS / certificate search** — Frazer CMS runs on Apache with a consistent Server header. Tools like Shodan or Censys could surface all Frazer hosts at scale (future work).

### MN Funeral Homes Checked (June 11, 2026)

Only **Gill Brothers** confirmed Frazer CMS out of 20+ checked. Most MN funeral homes use other platforms (FrontRunner, Batesville, WordPress). Don't over-invest in finding Frazer homes in MN — the real volume is nationwide.

### Nationwide Discovery

Use SearXNG or targeted searches:
- `"obituaries-sitemap" "sitemap.xml" funeral`
- `inurl:obituaries-sitemap filetype:xml`
- Check Frazer's own website for client directory

## City-Tagged Universal Scraper

For multi-city deployments, use the universal `frazer-scraper.py` that takes a `--city` parameter. This single script handles discovery, scraping, and city-tagged inserts for any city:

```bash
python3 scripts/shared/frazer-scraper.py --city chicago --scrape
python3 scripts/shared/frazer-scraper.py --city nashville --discover
python3 scripts/shared/frazer-scraper.py --city atlanta --test
```

### Tagging Convention

Each lead gets tagged so city scouts don't mix data:

| Field | Value | Example |
|-------|-------|---------|
| `source` | `frazer_cms_funeral_{city}` | `frazer_cms_funeral_chicago` |
| `city` | Obituary city | `Chicago` |
| `location_city` | Obituary city | `Chicago` |
| `location_state` | State | `IL` |
| `person_uuid` | `NULL` (⚠️ never use default) | `NULL` |
| `metadata->>'city'` | Standardized city name | `chicago` |

### Discover + Scrape Flow

1. **Discover:** Check known funeral homes in the city for Frazer CMS signature
2. **Save:** Write discovered homes to `config/{city}/frazer_targets.json`
3. **Scrape:** Load targets, fetch all sitemaps, insert + tag
4. **Report:** City-specific summary with lead counts

The script handles all three cities (Chicago, Nashville, Atlanta) from the same codebase — just pass `--city`.

### Step 1: Get Sitemap Index

```python
def get_sitemap_index(url):
    sm_url = f"{url}/sitemap.xml"
    xml = fetch(sm_url)
    sitemaps = re.findall(r'<loc>([^<]+obituaries-sitemap[^<]+)</loc>', xml)
    return sitemaps
```

### Step 2: Parse Each Sitemap

```python
def parse_obituary_sitemap(xml_text):
    urls = re.findall(r'<loc>([^<]+)</loc>', xml_text)
    lastmods = re.findall(r'<lastmod>([^<]+)</lastmod>', xml_text)
    
    entries = []
    for i, url in enumerate(urls):
        name = re.search(r'/obituaries/([^/?]+)', url)
        name = name.group(1).replace('-', ' ').title() if name else ""
        obid = re.search(r'obId=(\d+)', url)
        obid = obid.group(1) if obid else ""
        date = lastmods[i][:10] if i < len(lastmods) else ""
        
        entries.append({"url": url, "name": name, "obid": obid, "date": date})
    return entries
```

### Step 3: Insert into DB with City Tagging

Each lead gets tagged with its city so scouts don't mix leads:

Insert into `lead_scraper.obituary_raw`:
```sql
INSERT INTO lead_scraper.obituary_raw
    (url, source, raw_html, full_name, city, state, death_date, newspaper, fetched_at)
VALUES
    ('{url}', 'frazer_sitemap_{city}', '<!-- {name} / {funeral_home} -->',
     '{name}', '{city}', '{state}', '{date}'::date, '{funeral_home}', NOW())
ON CONFLICT (url) DO NOTHING;
```

Also insert into `lead_scraper.oliabo_leads` for MSV enrichment — tag with source `frazer_cms_funeral_{city}`:
```sql
INSERT INTO lead_scraper.oliabo_leads
    (full_name, source, city, location_city, location_state, person_uuid, metadata, status, notes)
VALUES
    ('{name}', 'frazer_cms_funeral_{city}',  -- e.g. 'frazer_cms_funeral_chicago'
     '{city}', '{city}', '{state}',
     NULL,  -- ⚠️ MUST set NULL, not gen_random_uuid()
     '{{"source": "frazer_cms_funeral_{city}", "city": "{city}", "funeral_home": "{home}"}}'::jsonb,
     'new',
     'Frazer CMS obituary - {home} ({city})')
```

**City-tagged source pattern:** `frazer_cms_funeral_{city}` (e.g., `frazer_cms_funeral_chicago`, `frazer_cms_funeral_nashville`). Each scout queries `WHERE source LIKE '%chicago%'` to get only their leads. The `metadata->>'city'` field can also be used for filtering: `WHERE metadata->>'city' = 'chicago'`.

## ⚠️ Critical DB Gotchas for `oliabo_leads`

From hard-won debugging (June 11, 2026):

1. **`city` is NOT NULL** — always provide it. There's also `location_city`/`location_state` (nullable), but `city` is required.
2. **`person_uuid` MUST be NULL** — The column default `gen_random_uuid()` generates a UUID that doesn't exist in `lead_scraper.people`, triggering a foreign key violation. Always write `NULL` explicitly.
3. **No `state` column** — use `location_state` instead.
4. **`ON CONFLICT DO NOTHING` works** even without a unique constraint — it just doesn't catch duplicates (acceptable for enrichment pipeline).

## Known Frazer CMS Homes

### Confirmed
| Name | URL | Location | Obits | 
|------|-----|----------|-------|
| Gill Brothers | gillbrothers.com | Minneapolis, MN | 5,872 (2018-2026) |

### To Verify
| Name | URL | Notes |
|------|-----|-------|
| Osceola Memory Gardens | osceolamemgds.com | Found via search |
| Obits MLive | obits.mlive.com | Michigan aggregation |
| Kissimmee (Legacy partner) | legacy.com | Via legacy sitemap |

## Estimated Yield

- Per Frazer home: ~5,000 obituaries average
- 10 MN homes = 50K obits × 3-8 survivors each = **150K-400K living leads**
- Nationwide: ~3,000 Frazer homes = 15M+ obituaries

## Production Script

The working scraper is deployed at:
`~/scraping-tools/scripts/frazer-obit-scraper.py` on foxtrot4

Commands:
```bash
python3 frazer-obit-scraper.py discover        # Find Frazer homes
python3 frazer-obit-scraper.py scrape           # Scrape all discovered
python3 frazer-obit-scraper.py scrape-mn        # MN homes only
python3 frazer-obit-scraper.py full-gill        # All 5,872 Gill Bros obits
```

## City-Specific Discovery Results

See `references/city-discovery-results.md` for the detailed breakdown of what Frazer homes were found for Chicago, Nashville, and Atlanta (June 11, 2026).

**TL;DR:** Chicago and Atlanta had strong Frazer finds (Brady-Gill → 3,350, Osceola → 6,721). Nashville had zero — TN funeral homes use a different CMS ecosystem entirely.

## Pitfalls

- **Discovery is hard** — Most funeral homes use OTHER CMS platforms (not Frazer). Frazer is one of many. Don't spend too long finding Frazer homes; instead, scrape the ones you find hard.
- **Survivor names are in the obituary page HTML** — sitemaps only give the deceased name. To get living leads, you must scrape the actual obituary page.
- **No rate limiting on sitemaps** — individual obituary pages may have different rules.
- **Sitemap files are XML not gzip** — despite `.xml.gz` extension.
- **`person_uuid=NULL`** — always, always set this. The default will burn you.

## References

- `lead-finding-free-sources/references/frazer-cms-sitemap-pattern.md` — Static pattern reference
- `scraping-infrastructure` — Server setup, DB access, scheduler deployment
- `references/newspaper-sitemap-overlap.md` — Why newspaper sitemaps don't yield new data (save yourself the debugging time)
- `lead-campaign-management` — Quality scoring, paced sending, vetting strategy
- `lead-scout-training/references/chicago-launch-plan.md` — How to spin up a new city scout (template for Chicago/Nashville/Atlanta)
