# Lead Source Reference — By Tier

## Tier 1: High Yield, Immediate Value

| Source | Method | Yield | Emails? | Script |
|--------|--------|-------|---------|--------|
| **Frazer CMS Funeral Homes** | Sitemap scraping | 5K-10K obits per home | No (needs MSV) | `frazer-obit-scraper.py` |
| **Legacy.com Paid-Obits** | Sitemap scraping | ~5K/day nationwide | No (needs MSV) | `legacy-nationwide.py` |
| **NPI Healthcare Providers** | API query | 2K+ per city run | No (has phone) | `npi-provider-scraper.py` |
| **Tennessean / Newspaper Sitemaps** | XML sitemap | 10K per paper | No (needs MSV) | `newspaper-obit-scraper.py` |

## Tier 2: Medium Yield, Supplementary

| Source | Method | Yield | Emails? | Script |
|--------|--------|-------|---------|--------|
| **Legacy Guestbook API** | JSON API (no auth) | 3-15 per obit | No (has name+city) | `legacy-guestbook-scraper.py` |
| **Echovita** | Public sitemap | ~2,500 US obits | No | `echovita-scraper.py` |
| **Regional Funeral Homes** | Direct scrape | Varies | No | Custom per home |
| **Church Directories** (CLC) | HTML scrape | 280+ clergy | Yes (some) | `church-scraper.py` |

## Tier 3: Public Records (New, June 11 2026)

| Source | Method | Yield | Emails? | Notes |
|--------|--------|-------|---------|-------|
| **FEC Campaign Finance** | Bulk ZIP download | 1.7GB file, all MN donors | No (name+city+employer) | Stream-process, MN filter |
| **MN Business Filings** | Web search | Varies | No | SPA portal |
| **Hennepin County Property** | Web search | Varies | No | SPA portal |
| **MN Marriage Licenses** | Web search | Varies | No | Web form |

## Tier 4: Future / Blocked

| Source | Status | Why |
|--------|--------|-----|
| Star Tribune obituaries | 🔒 Blocked | Vercel/Cloudflare (Meghan working) |
| 832 newspaper sitemaps | 🔴 Duplicate | Same data as paid-obits |
| County coroner records | 📋 Planned | Scattered, no standard API |
| Individual funeral homes | 📋 Planned | Different CMS per home |

## Key Insight

The bottleneck is NOT names — it's **emails**. Frazer CMS, NPI, Legacy, and church directories all produce names by the thousands. But MSV enrichment is the only pipeline that converts names into email addresses. Every new source = more names for MSV to enrich.
