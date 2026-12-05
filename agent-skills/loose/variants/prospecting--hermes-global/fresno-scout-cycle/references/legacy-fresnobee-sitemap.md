# Legacy.com Fresno Bee Sitemap (Verified Jul 14, 2026)

## Source
`https://www.legacy.com/obituaries/fresnobee/obituary-sitemap.xml`

## Format
Unlike paid-obit sitemaps, the Fresno Bee sitemap uses standard format with `<news:title>` tags:

```xml
<url>
  <loc>https://www.legacy.com/us/obituaries/fresnobee/name/paul-bowen-obituary?id=61937440</loc>
  <lastmod>2026-07-10T18:25:00+00:00</lastmod>
</url>
```

## Name Extraction
Name is embedded in `<news:title>`:
```
<news:title>Paul Bowen Obituary - Bend, OR - Fresno Bee</news:title>
```

Pattern: `re.search(r'<news:title>([^Obituary]+) Obituary', html)`

**Note:** Many entries have cities OUTSIDE Fresno metro (Bend OR, etc.). Filter by Fresno/CA in title or URL.

## Survivor Extraction
Individual obituary pages are Next.js/React rendered. Person data is in escaped JSON within `self.__next_f.push(...)` calls.

Extraction pattern (escaped quotes in HTML):
```python
# Double-escaped: raw HTML has \\"full_name\\":\\"Name\\"
# Python regex sees: \"full_name\":\"Name\"
names = re.findall(r'\\\"full_name\\\"\\\"\\\":\\\"([^\\\"]+)\\\"\\\"', html)
```

No `__NEXT_DATA__` script tag — use regex on raw HTML.

## Count
Approximately 50-60 obituaries in the sitemap. Filter for Fresno/Clovis/Madera/Visalia/Tulare/Hanford in title.

## Storage
- `source='fresno_obituary_survivor'`
- `status='pending'` (name-only, needs enrichment)
- `quality_score=30` (names only)