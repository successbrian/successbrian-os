# Per-City Scraping Infrastructure

## Problem
Multiple Lead Scouts share the same DB. Without tagging, leads from different cities get mixed.

## Solution: City-Tagged Data
Every lead tagged at insertion time with source = '{type}_{city}'.
Examples: frazer_cms_funeral_chicago, legacy_guestbook_chicago, nashville_tennessean

Query: WHERE source LIKE '%chicago%' AND status NOT IN ('chicago_invited','deceased','bad')

## One Script, Per-City Entry Points
scripts/shared/frazer-scraper.py --city chicago|nashville|atlanta
scripts/shared/guestbook-scraper.py --city chicago|nashville|atlanta

## Foxtrot4 Scheduler
systemd user service at ~/scraping-platform/scripts/platform-scheduler.py
City jobs: 7:30-8:00 Frazer, 9:30-10:30 guestbook, 14:00-15:00 afternoon batches
Restart: systemctl --user restart scraping-platform

## City Results (June 11, 2026)
Chicago: 3,628 (Brady-Gill Frazer CMS)
Nashville: 10,383 (Tennessean newspaper sitemap — TN has NO Frazer homes)
Atlanta: 6,967 (Osceola Frazer CMS)

## Source Availability by City

| City | Frazer CMS | Newspaper Sitemap | Echovita | Guestbook API |
|------|-----------|-------------------|----------|--------------|
| Chicago (IL) | ✅ Brady-Gill (3,350) | ✅ Chicago Tribune | ✅ 2,500 US obits | ✅ If obits aged |
| Nashville (TN) | ❌ None found | ✅ Tennessean (10K) | ✅ 2,500 US obits | ✅ If obits aged |
| Atlanta (GA) | ✅ Osceola (6,721) | ✅ AJC / others | ✅ 2,500 US obits | ✅ If obits aged |

**Key finding:** The Tennessean sitemap at `legacy.com/obituaries/tennessean/obituary-sitemap.xml` is the ONLY high-volume source for TN. No Frazer CMS funeral homes were found in Tennessee across 10+ checks.
