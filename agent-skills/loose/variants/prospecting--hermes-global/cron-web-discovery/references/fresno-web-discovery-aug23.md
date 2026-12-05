# Aug 23, 2026 — Psychology Today Directory Discovery

## Key Finding

When NPI Registry API is fully saturated and `web_search` TOOL returns Wikipedia noise
for local Fresno queries, the **Psychology Today therapist directory** is a productive
source of real person leads with Fresno-area phone numbers.

## Why Psychology Today Works

- Serves **static HTML** directory pages (no JS rendering required)
- 20 profiles per page, 10-15+ pages per city
- Names extractable from **URL slugs**: `/amber-atwood-fresno-ca/953418` → "Amber Atwood"
- Phone numbers in **JSON-LD** (`<script type="application/ld+json">`) on directory pages
  — no need to visit individual profile pages (which time out via curl)
- Specialty filters available: `?specialty=17` (nutrition/wellness), `?specialty=4` (child)

## URL Patterns

```
https://www.psychologytoday.com/us/therapists/ca/{city}?page={N}
https://www.psychologytoday.com/us/therapists/ca/{city}?specialty={id}&page={N}
```

Cities: fresno, clovis, madera, visalia, tulare, hanford, bakersfield, porterville
Pages: 5-15 per city depending on size

**Subdirectory paths that DON'T work (404):**
- `/us/nutritionists/ca/fresno`
- `/us/counselors/ca/fresno`
- `/us/marriage-and-family-therapists/ca/fresno`
- Only `/us/therapists/ca/{city}` is valid

## Extraction Pattern

1. `curl -sL --compressed -A "Mozilla/5.0..." URL` — directory pages only
2. Extract profile URLs: `re.findall(r'/us/therapists/[a-z0-9-]+/[0-9]+', body)`
3. Extract names from URL slugs: `re.match(r'/us/therapists/([a-z]+(?:-[a-z]+)+)-ca/', pp)`
4. Extract phones from JSON-LD on directory page (not profile pages)
5. Filter: remove therapy specialty names, insurance company names, role-based names

## Other Working Sources This Session

| Source | Technique | Leads | Contact Info |
|--------|-----------|-------|-------------|
| GrowTherapy.com | `re.findall(r'"name":"([^"]+)"', body)` | 38 | Name only |
| Meetup.com/find | Extract `__NEXT_DATA__` JSON → person names | ~24 | Name only |

## Blocked MLM Sources (Complete)

All MLM company "find a consultant" pages are blocked in cron mode:
- Arbonne: 403, doTERRA: 404, Norwex: 200-but-empty, Pampered Chef: 403
- Mary Kay: 404, Scentsy: 404, Rodan+Fields: 404, Tupperware: 404
- Avon: redirect, Herbalife: 200-but-redirect, Beachbody: JS shell

## Aug 23 Session Results

- 1,157 new leads from Psychology Today directory (448 with phone)
- 95 from Bakersfield/Porterville
- 124 from extended pages + Meetup
- 115 from Psychology Today pages 16-20 + specialty filters
- Total session: **1,157 new leads** inserted into `people_unified`
- Pipeline: 830,620 total, 736,543 Fresno metro
- `web_search` TOOL (DDG): Returns Wikipedia noise / celebrity gossip — unusable for local queries
