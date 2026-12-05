# Frazer CMS Funeral Home Sitemaps — Scalable Obituary Source

Discovered: June 11, 2026
Author: Oliabo Edina Agent
Source: Gill Brothers Funeral Home (Edina, MN) — confirmed pattern

## Overview

Thousands of funeral homes nationwide use **Frazer CMS** (also known as Argos/Frazer) for their websites. Frazer generates XML sitemaps in a consistent, predictable pattern that exposes ALL obituaries for that funeral home — including historical ones going back years.

**Gill Brothers** (Edina area) confirmed: 5,872 obituaries across 6 sitemaps, dating from 2018 to 2026. One single Frazer home.

## Sitemap Discovery Pattern

The standard Frazer CMS sitemap index lives at:

```
https://[funeralhome].com/sitemap.xml
```

This returns a sitemap index pointing to:

```
/static-sitemap.xml              — static pages (about, services, etc.)
/obituaries-sitemap/1.xml.gz     — obituary entries (most recent)
/obituaries-sitemap/2.xml.gz     — obituary entries
/obituaries-sitemap/{N}.xml.gz   — obituary entries (oldest)
```

**Note:** The `.xml.gz` extension is misleading. The server serves plain XML, not gzip. Just request the URL and parse as XML directly.

## Confirmed Example — Gill Brothers Funeral Home

```bash
curl -s -H "User-Agent: Mozilla/5.0" "https://www.gillbrothers.com/sitemap.xml"
```

Returns 6 obituary sitemaps:

| Sitemap | Obituaries | Date Range |
|---------|-----------|------------|
| 1 | 1,000 | 2018-12-06 to 2019-04-16 |
| 2 | 1,000 | 2019-04-16 to 2019-09-20 |
| 3 | 1,000 | 2019-09-20 to 2019-10-10 |
| 4 | 1,000 | 2019-10-10 to 2020-02-29 |
| 5 | 1,000 | 2020-02-29 to 2026-04-10 |
| 6 | 872 | 2023-01-05 to 2026-06-11 |
| **Total** | **5,872** | **2018-2026 (~7 years)** |

## Sitemap Entry Format

```xml
<url>
  <loc>https://www.gillbrothers.com/obituaries/Donald-Pendergast?obId=4309493</loc>
  <lastmod>2019-04-16</lastmod>
  <changefreq>yearly</changefreq>
</url>
```

Each entry contains:
- **`<loc>`** — Full URL to the obituary page. URL includes:
  - Deceased name as slug (`Donald-Pendergast`)
  - `obId` parameter (unique numeric identifier)
- **`<lastmod>`** — Last modified date (roughly correlates with death date)

## How to Find Frazer CMS Homes

Frazer CMS powers an estimated 3,000-5,000 funeral homes in the US. To find them in your target area:

### Method 1: Known Local Homes
Check the funeral homes in your target city. Many will use Frazer:
- Gill Brothers (Minneapolis/Edina)
- Washburn-McReavy (Minneapolis — behind Cloudflare, but RSS feed works)
- Morris Nilsen (Richfield — WordPress, not Frazer)
- Gearty-Delmore (Plymouth — custom)
- Cremation Society of MN (custom)

### Method 2: Sitemap Probe
For any funeral home URL, check:
```
https://[funeralhome].com/sitemap.xml
```
If it returns a Frazer-style sitemap index (with `/obituaries-sitemap/` paths), it's Frazer.

### Method 3: Google Dorking
```
site:[funeralhome].com inurl:obituaries-sitemap
```

## Data Extraction

### Step 1: Fetch sitemap index
```python
import urllib.request, re, xml.etree.ElementTree as ET

def get_obituary_sitemaps(fh_url):
    """Get all obituary sitemap URLs from a Frazer CMS funeral home."""
    url = f"{fh_url}/sitemap.xml"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        xml_text = r.read().decode("utf-8", errors="ignore")
    root = ET.fromstring(xml_text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [loc.text for loc in root.findall(".//sm:loc", ns)
            if "obituaries-sitemap" in (loc.text or "")]
```

### Step 2: Parse obituary URLs from each sitemap
```python
def parse_obituary_sitemap(url):
    """Parse one Frazer sitemap and return list of obit URLs with dates."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        xml_text = r.read().decode("utf-8", errors="ignore")
    root = ET.fromstring(xml_text)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = []
    for url_elem in root.findall(".//sm:url", ns):
        loc = url_elem.find("sm:loc", ns)
        lastmod = url_elem.find("sm:lastmod", ns)
        if loc is not None and loc.text:
            urls.append({
                "url": loc.text,
                "lastmod": lastmod.text[:10] if lastmod is not None and lastmod.text else "",
            })
    return urls
```

### Step 3: Extract deceased name from URL slug
The URL slug usually contains the full name: `/obituaries/Donald-Pendergast?obId=4309493`

```python
import urllib.parse
def extract_name_from_url(url):
    path = urllib.parse.urlparse(url).path
    # Get last path segment before query
    slug = path.rstrip("/").split("/")[-1]
    # Replace hyphens with spaces
    name = slug.replace("-", " ")
    # Handle obId parameter in slug (rare)
    name = name.split("?")[0]
    return name.strip()
```

## Storage Pattern

Store Frazer CMS obituaries in `lead_scraper.obituary_raw`:

```sql
INSERT INTO lead_scraper.obituary_raw 
    (url, source, raw_html, full_name, city, state, death_date, newspaper, fetched_at)
VALUES 
    ('<url>', 'frazer_cms', '<placeholder>', '<name>', '<city>', 'MN', '<date>'::date, '<funeral_home_name>', NOW())
ON CONFLICT (url) DO NOTHING;
```

## Estimated Yield

| Scope | Homes | Obits per Home | Total |
|-------|-------|----------------|-------|
| Edina area (5-10 homes) | 8 | 5,000 | 40,000 |
| Twin Cities metro (30-50 homes) | 40 | 5,000 | 200,000 |
| Minnesota statewide (100+ homes) | 100 | 3,000 | 300,000 |
| National (3,000+ Frazer homes) | 3,000 | 3,000 | 9,000,000 |

## Pitfalls

1. **Not all obit pages are accessible.** Some Frazer homes protect individual obit pages behind JS rendering. The sitemap URLs are public but the page content may require a browser.
2. **`lastmod` is not `death_date`.** The sitemap's lastmod date is when the page was last modified, which may be years after the death. Use it as a rough filter, not exact.
3. **`obId` is unique per funeral home, not globally.** Two different Frazer homes could have the same obId for different people.
4. **Not all funeral homes use Frazer.** Other common CMS platforms: Batesville, FrontRunner Pro, WordPress (with obituary plugin), custom. Check the sitemap pattern to identify the platform.
5. **Some Frazer homes are behind Cloudflare.** Washburn-McReavy in Minneapolis uses Frazer CMS through Cloudflare. The sitemap XML may still be accessible (Cloudflare doesn't block sitemap bots by default), but individual page fetches may get challenge pages.
