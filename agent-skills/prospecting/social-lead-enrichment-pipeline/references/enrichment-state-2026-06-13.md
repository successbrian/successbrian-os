# Enrichment Pipeline State — June 13, 2026

Baseline snapshot of the enrichment pipeline after 36 hours of operation.

## Core People Table

`people_unified.people.people` — **1,772,053** records

### Enrichment Coverage

| Layer | Count | % of Total |
|-------|-------|-----------|
| Has primary_email | 36,176 | 2% |
| MSV phone lookup done | 56,383 | 3.2% |
| MSV found phone | 46,535 (82% hit rate) | — |
| Maigret social lookup | 2 | 0.0001% |
| SearXNG web enrichment | 61 | 0.003% |
| Phone + Social | 1 | — |
| Fully enriched (all 3) | 0 | 0% |
| Untouched (no enrichment) | 1,715,610 | 96.8% |

### Data Volumes (Related Tables)

| Table | Records | Note |
|-------|---------|------|
| people.phones | 2,603,416 | 51,714 people have phone records |
| people.emails | 1,230,949 | 45,357 people have secondary emails |
| people.social_profiles | 62 | 21 people have social profiles (all Instagram) |
| people.mlm_affiliations | 21 | Only Sipology (21 social_followers) |
| people.pipelines | ~5,400 | 4,780 oliabo_zoom suspect, 289 oliabo_edina prospect |

### MSV Throughput (Last 7 Days)

| Day | MSV Done | Phone Found | No Match | % Found |
|-----|----------|-------------|----------|---------|
| Jun 12 | 22,514 | 18,887 | 3,613 | 84% |
| Jun 11 | 29,772 | 24,103 | 5,641 | 81% |
| Jun 10 | 4,097 | 3,545 | 552 | 87% |

MSV scrapers were active Jun 10-12 but have slowed since Jun 12 18:00 (96 that hour, then stop).

### Social Finder Bottleneck

**maigret_date hourly activity:** 2 lookups total on Jun 13 (03:00 hour). Process effectively stalled.

The social finder (maigret/holehe) is the single biggest bottleneck:
- Theoretical max: ~400/hr (5-10s per email check)
- Actual: 8-12/hr (rate limited or resource constrained)
- Pending: ~40K emails queued for social lookup
- Time to clear at current rate: ~138 days

### Untouched Emails

**8,003** people have `primary_email` but:
- No MSV phone lookup (msv_date IS NULL)
- No pipeline entry (not in pipelines table)

These are the highest-ROI targets for immediate enrichment.

## Source Breakdown

### Tracey Biller Sources

| Source | Total | Has Email | MSV Enriched | % Enriched |
|--------|-------|-----------|-------------|-----------|
| tracey_biller:hawaii | 12,260 | 4,855 | 16 | 0.1% |
| tracey_biller:hot_list | 4,511 | 776 | 2,051 | 45% |
| tracey_biller:nutrition_networkers | 2,371 | 1,098 | 2 | 0.08% |

Hot list is half-enriched. Hawaii (4,855 emails) and Nutrition Networkers (1,098 emails) are virtually untouched.

### MLM Companies in DB

| Company | People | All Roles | Notes |
|---------|--------|-----------|-------|
| Sipology | 21 | social_follower | From IG follower import |
| Monat | 12 hits (name-based) | 1 enriched | Via msv-relative matches, not pipeline |

No Eniva, Monavie, Vasayo, Herbalife, Melaleuca, or Amway in mlm_affiliations table.

### Pipeline Distribution

| Pipeline | Status | Count |
|----------|--------|-------|
| oliabo_zoom | suspect | 4,780 |
| oliabo_chicago | suspect | 323 |
| oliabo_edina | prospect | 289 |
| oliabo_edina | suspect | 13 |

Only 5,405 leads in any pipeline. 56 people have a `status` value on the people table itself (48 suspect, 8 prospect).

## Daemon Health

| Daemon | Status | Last Activity |
|--------|--------|--------------|
| MSV scrapers (×4) | ✅ | Jun 12 18:00 (last batch) |
| Enrichers (×5) | ✅ | ~1,448/hr |
| Social finder (×1) | ⚠️ 8-12/hr | 2 on Jun 13 |
| NPI scraper | ❌ Dead (restarted by Vera, died again) | — |
| Spokeo scraper | ❌ Dead | — |
| PeopleFinder | ❌ Dead | — |
| IG daemon | ❌ Script missing from workspace | — |
| thatsthem | ✅ | Active |
| pt_scraper | ✅ | Active |
| MSV Redis bridge | ⚠️ Active but stalled | 0 Gamma results/hr |

## Key Actions Needed

1. **Feed 8K untouched primary emails through MSV** — highest ROI
2. **Route Tracey Biller Hawaii (4,855 emails) to MSV** — they're loaded but cold
3. **Fix social finder throughput** — single instance at 8-12/hr can't clear 40K pending
4. **Create or restore IG daemon script** — missing from workspace
5. **Route 32K+ email-having leads into outreach pipelines** — biggest untapped asset
