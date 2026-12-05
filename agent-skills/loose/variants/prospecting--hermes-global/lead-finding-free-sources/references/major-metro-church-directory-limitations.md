# Major-Metro Church Staff Directory Limitations

**Confirmed:** Jul 12, 2026 — Chicago  *Also affects:** Atlanta, NYC, LA, and any large metro with modernized church websites.

## The Problem

Church staff directories are rated ⭐⭐⭐⭐⭐ in the free-sources guide because small-to-mid-size churches (Edina, Nashville) use simple Squarespace or static WordPress that serve staff names and emails in clean HTML. **Major metros are different.** Large Chicago churches use:
- Modern Next.js sites (JS-rendered, no HTML content)
- WordPress with aggressive caching plugins (CFN #0005 errors)
- Divi themes with JS-lazy-loaded staff sections
- Custom React frontends

**Result:** `curl` with `User-Agent: Mozilla/5.0` returns empty shells, 404s, or Cloudflare challenge pages.

## Tested Chicago Churches (Jul 12, 2026) — All Failed via Curl

| Church | URL tried | Result |
|--------|-----------|--------|
| Holy Name Cathedral | `/our-staff/`, `/about/parish-staff/` | 404 |
| Fourth Presbyterian | `/about/staff/`, `/staff` | 404 |
| Moody Church | `/staff/`, `/about/leadership/` | Empty JS shell |
| Willow Creek | `/about/staff`, `/about/our-leadership` | Empty JS shell |
| St. Alphonsus | `/staff` | JS-rendered skeleton |
| Old St. Pat's | `/parish/staff`, `/staff` | 404 |
| St. Chrysostom's | `/staff/` | DNS failure |
| St. Paul's Chicago | `/about/staff/` | DNS failure |
| St. Clement | `/staff/` | SSL error |
| Trinity UMC Chicago | `/staff` | SSL error |
| Grace Chicago | `/our-team/` | Empty JS shell |
| Lincoln Park Presbyterian | `/staff/` | 1 generic email only |
| Ravenswood Baptist | `/staff/` | 404 |
| Christ Church Chicago | `/staff/` | 404 |
| St. Luke's Chicago | `/about/staff` | DNS failure |
| St. James Cathedral | `/staff/` | 404 |

**Success rate: 0%** for individual staff emails from 16+ Chicago church staff pages.

## What DID Work (Chicago)

| Approach | Result |
|----------|--------|
| **NPI Registry API** (31 suburbs × 13 taxonomies) | **5,454 leads**, all with phones, ~2 min |
| Small suburban church with static HTML (if found) | Requires suburban crawl — JS risk lower |

## Detection Pattern

Before investing time in a church staff directory crawl, test the first 3 URLs:

```bash
curl -sL -A "Mozilla/5.0" --max-time 10 "https://church.org/staff" | grep -oiP '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}' | sort -u
```

- **≥2 real person emails →** Full crawl is worth it (Squarespace/static site)
- **0-1 generic emails →** JS-rendered or empty — PIVOT to NPI or other source
- **404/CFN error →** Wrong path or Cloudflare — try alternate paths, then give up

## Takeaway

For major metros (Chicago, Atlanta, NYC, LA, Dallas), **skip church staff directories** as a primary source. The yield-per-effort ratio is near-zero. Use NPI Registry API instead — it covers the same wellness-adjacent professionals (chiropractors, physical therapists, nutritionists, acupuncturists) at vastly higher scale with no JS-rendering issues.
