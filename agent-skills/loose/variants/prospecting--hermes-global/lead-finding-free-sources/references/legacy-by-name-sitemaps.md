# Legacy.com By-Name Sitemaps — Full Historical Archive

Discovered June 10, 2026. Legacy.com's full obituary archive is accessible via alphabetical by-name sitemaps.

## URL Pattern

```
https://www.legacy.com/obituaries/name/by-name-sitemap-{N}.xml
```

N ranges from 1 to ~240 (beyond ~240 returns empty XML skeleton — 176 bytes, no `<url>` elements).

## Size

- ~240 valid sitemaps × ~50,000 entries each = **~12 million obituaries**
- Each full sitemap is ~5.1 MB
- Total download: ~1.2 GB of XML
- Beyond sitemap ~240, entries taper off (partially-filled sitemaps)

## XML Structure

Simple, no dates or metadata:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="https://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://www.legacy.com/obituaries/name/aab/justin</loc></url>
  <url><loc>https://www.legacy.com/obituaries/name/aamold/albert</loc></url>
  ...
  <!-- ~50,000 entries -->
</urlset>
```

## Individual Page Behavior

**The individual URLs do NOT serve static obituary pages.** They redirect to:
```
/obituaries/search?query={name}
```

Which is a Next.js search results page (~780KB HTML) with the person's data embedded in React Server Components serialized format (`self.__next_f.push(...)`).

## Extracting Person Data from Search Pages

The data is in escaped JSON format within React hydration chunks:

```python
import re
from urllib.request import Request, urlopen

ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
url = 'https://www.legacy.com/obituaries/name/patricia-carlson-obituary?id=61664175'
req = Request(url, headers={'User-Agent': ua})
with urlopen(req, timeout=15) as r:
    html = r.read().decode('utf-8', errors='ignore')

# Extract names (escaped JSON pattern)
names = re.findall(r'\\"full_name\\":\\"([^\\]+)\\"', html)

# Extract cities/localities
cities = re.findall(r'\\"locality\\":\\"([^\\]+)\\"', html)

# Extract bios (obituary text)
bios = re.findall(r'\\"bio\\":\\"([^\\]{30,}?)\\"', html)
```

Key: The escaped pattern `\"key\":\"value\"` is the format in the raw HTML (double-backslash-escaped in the React RSC payload format).

## What You Get from the Search Page

- `full_name` (50+ per page — search results from the full Legacy database)
- `locality` (city) 
- `bio` (obituary body text)
- `person_id`
- `death_date`, `birth_date`
- `obituaries` array with funeral home info

**Caveat:** The search page returns MULTIPLE obituaries, not just the one requested. The URL's `id` parameter identifies the specific person, but the page loads the search results view showing many recent entries.

## Date Range (Verified June 11, 2026)

**The by-name sitemaps do NOT go back 10 years.** Maximum historical depth is **~1 year** from the present date.

| Source | Earliest Date Observed | Latest Date |
|--------|----------------------|-------------|
| By-name sitemap 1 | 2025-06-11 | 2026-06-11+ |
| Paid-obits sitemap 1 | Rolling 2-day window | Rolling 2-day window |
| Sitemap 15+ | Empty (no entries) | N/A |

**Verification method:** Fetched by-name-sitemap-1.xml, extracted all 50,000 `<lastmod>` dates, filtered for real years (2000-2030), confirmed earliest = 2025-06-11.

**Implication for historical backfill:** We cannot get "10 years of data" from Legacy.com sitemaps. The max is ~1 year. For 10-year backfill, we need Star Tribune archive or direct funeral home databases.

## Comparison with Paid-Obits Sitemaps

| Feature | Paid-Obits | By-Name |
|---------|-----------|---------|
| Coverage | Last 2 days only | Full archive (~1 year) |
| Number of entries | ~10K per batch | ~12M total |
| Has dates in XML | Yes (`<news:publication_date>`) | Yes (`<lastmod>` — ~1 year cap) |
| Has city in XML | Yes (from `<news:title>`) | No |
| Individual page fetch needed? | Yes, for full text | Yes, for full text |
| Rate limit observed | None (1s delay fine) | None (1s delay fine) |

## Use Cases

1. **Daily incremental (paid-obits):** Run daily at 8am. Catches everything new. ~10K/day. **7 days a week** (verified: Tuesday 5,102, Wednesday 4,673, Thursday 1,080 partial).
2. **Historical backfill (by-name):** For getting up to ~1 year of historical data. Must download all ~240 sitemaps, parse URLs, store in staging. Then batch-fetch individual search pages for MN entries to extract bio/survivors.
3. **MN-only historical:** After parsing all URLs from by-name sitemaps, filter to MN cities (from individual page fetch). Estimated ~50K-100K MN entries in the full archive.

## Detection: Finding the Last Valid Sitemap

```bash
# Binary search for the last non-empty sitemap
low=1; high=500
while [ $low -le $high ]; do
    mid=$(( (low + high) / 2 ))
    size=$(curl -s -o /dev/null -w "%{size_download}" -L \
        -H 'User-Agent: Mozilla/5.0' \
        "https://www.legacy.com/obituaries/name/by-name-sitemap-${mid}.xml")
    if [ "$size" -gt 100 ]; then
        low=$((mid + 1))
    else
        high=$((mid - 1))
    fi
done
echo "Last valid sitemap: $high"
```

Result (June 10, 2026): by-name-sitemap-437.xml returned 176 bytes (empty shell). The last populated sitemap was ~240.
