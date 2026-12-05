# Echovita Sitemap Details

Discovered June 11, 2026. Echovita.com exposes a public obituary sitemap at:

```
https://www.echovita.com/us/sitemap-obit-2500
```

## Format
Standard XML sitemap. No `<news:title>` tags. Each entry:
```xml
<url>
  <loc>https://www.echovita.com/us/obituaries/mn/blue-earth/tammy-beam-21672018</loc>
  <lastmod>2026-06-11</lastmod>
  <changefreq>hourly</changefreq>
  <priority>1</priority>
</url>
```

## Volume
- Base sitemap: 2,502 entries (~2,500 actual obituaries)
- Additional numbered sitemaps (`sitemap-obit-2500-2` through `sitemap-obit-2500-N`): contain only 2 URLs each (index pages, no obituaries)
- `us/sitemap-obithuman-50`: 50 latest entries
- Canadian and Australian variants also available

## URL Parsing
URL format: `/us/obituaries/{state}/{city}/{name-slug}-{id}`

```python
parts = url.split('/')
state_code = parts[5]  # 'mn', 'il', 'tn', etc.
city = parts[6].replace('-', ' ').title()
name_slug = parts[7]
# Strip trailing numeric ID
import re
name = re.match(r'^(.+?)-\d+$', name_slug).group(1).replace('-', ' ').title()
```

## State Distribution (from sitemap 1)
Top 10: TX(221), OH(141), NY(130), PA(118), NC(115), GA(109), FL(106), IL(99), CA(98), MI(88)

## Access
No rate limiting observed. robots.txt allows most paths, disallows only sensitive actions (checkout, login, add-obituary, pdfs).
