# Newspaper Sitemap Overlap — Why They Don't Yield New Data

## Discovery (June 11, 2026)

Legacy.com exposes 832 newspaper-specific obituary sitemaps at:
`https://www.legacy.com/obituaries/{newspaper-slug}/obituary-sitemap.xml`

These contain URLs like:
`.../alamogordonews/name/shelia-pletcher-obituary?id=61659259`

## The Problem

**These URLs are identical to the ones in the paid-obits-from-last-2-days sitemaps.** The paid-obits sitemaps already capture every newspaper obituary URL because the URL patterns are the same — only the sitemap index path differs.

Proof:
- Alamogordonews sitemap: 6,317 entries, 2007-2026
- Already in DB from `legacy_paid_sitemap` source: 6,317 entries (exact same count)
- Every URL check returned "In DB: YES"

## What This Means

The 832 newspaper sitemaps are an **organizational view** of the same data — they group obituaries by newspaper partner. The underlying obituary URLs are already captured by the daily `legacy-nationwide.py` run that scrapes the `paid-obits-from-last-2-days` sitemaps.

## Do NOT Build

A newspaper-specific scraper is wasted effort. The paid-obits sitemaps are:
- More comprehensive (include ALL newspapers, not just the 832 partners)
- Updated more frequently (daily vs newspaper-specific)
- Already integrated into the pipeline

## What Actually Works

Sources that yield genuinely NEW data (not already in paid-obits):
1. **Frazer CMS funeral home sitemaps** — Different domain, different URLs
2. **Legacy.com Guestbook API** — Tribute writers, not obituary entries
3. **Individual funeral home websites** — Not in Legacy.com's network
4. **Star Tribune** (when unblocked) — Different source entirely
5. **County coroner records** — Public records, not obituary services
