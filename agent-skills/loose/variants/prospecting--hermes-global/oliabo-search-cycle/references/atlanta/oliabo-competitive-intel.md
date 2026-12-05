# Oliabo Competitive Intelligence — Atlanta Scout

Maintained by the Atlanta scout agent during each search cycle.
New web properties, social accounts, press, or competitor signals
discovered via `web_search` or `web_extract` during routine events
research should be logged here for fleet-wide awareness.

## Discovered Properties

### oliveyourhealth.com (Jul 12, 2026)
- **URL:** https://oliveyourhealth.com/
- **Type:** Oliabo founding team soft launch site
- **Key messaging:** "$0 to enroll, $0 to earn Level 1 commissions"
- **Notable:** Claims "unheard of in the industry" pricing model
- **Atlanta relevance:** Not confirmed Atlanta-specific, but signals aggressive team-building nationwide
- **Cycle source:** web_search during Jul 12, 2026 17:03 UTC cycle

### Oliabo Facebook Page (monitoring)
- **Page:** facebook.com/people/Oliabo-Official/61575863338361/
- **Metrics (Jul 12):** 758 likes, 235 talking about
- **Category:** Health/beauty
- **Trend:** Growing engagement (baseline needed — 235 talking-about indicates active content posting)

## Third-Party Reviews

### ScamsRadar Oliabo Review (Mar 2026)
- **URL:** https://scamsradar.com/oliabo-review/
- **Key content:** Compensation plan breakdown
- **Use:** Competitive intelligence for understanding MLM positioning and objection handling

### The Millionaire Drive Blog Oliabo Review (Mar 16, 2026)
- **URL:** https://themillionairedriveblog.com/oliabo-review/
- **Key content:** Product review (Prima Daily supplement) + comp plan overview
- **Notable:** Mentions leadership team experience in MLM (Kent Wood — CFO)

## Pipeline Stats Reconciliation

| Source | Count | Notes |
|--------|-------|-------|
| `people_unified.people.pipelines WHERE pipeline='oliabo_atlanta'` | 420,025 | Canonical pipeline total, stable |
| `ecosystem_central.lead_scraper.oliabo_leads` | 90,646 | Raw staging — significantly higher than previously reported "Scraper Raw" of 11,140 |
| Gap | ~329K | Most leads are pipelined from other sources, not the raw scraper staging table |

**Known issue:** The "Scraper Raw" metric in prior cycle reports (11,140) does not match `ecosystem_central.oliabo_leads` (90,646). This suggests either:
1. The 11,140 refers to a subset (e.g., `FILTER WHERE status = 'new'`)
2. A different staging table was queried
3. The staging table has grown significantly since the last report

**Recommendation:** Standardize the raw staging query to `SELECT COUNT(*) FROM lead_scraper.oliabo_leads` via the working `set +H; PGPASSWORD=...` pattern, and name the metric explicitly in cycle reports.

## Monitoring Checklist

Each cycle, check:
- [ ] Any new Oliabo-adjacent web domains (Google: `site:*.com "Oliabo" -site:oliabo.com`)
- [ ] Oliabo Facebook engagement trend (likes + talking-about)
- [ ] New third-party reviews or news articles
- [ ] Pipeline stat consistency (cross-check `people_unified` vs `ecosystem_central`)
