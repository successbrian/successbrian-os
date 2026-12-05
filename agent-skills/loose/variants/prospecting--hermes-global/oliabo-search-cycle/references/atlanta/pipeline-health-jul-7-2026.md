# Pipeline Health Assessment (Jul 7, 2026 Milestone)

## Current State

After the full Atlanta NPI crawl (85+ cities × 12+ taxonomy categories), the pipeline is as follows:

| Metric | Value |
|--------|-------|
| Total suspects in `oliabo_atlanta` | ~40,068 |
| With phone numbers | 27,343 (68%) |
| With email addresses | 23 (0.06%) |
| Status distribution | 100% suspect |

## Key Insight — Email Poverty Is the Bottleneck

| Source | Count | Has Phone | Has Email |
|--------|-------|-----------|-----------|
| NPI providers (85+ cities) | 33,100 raw → 13,602 unique | ✅ Yes (all) | ❌ Zero |
| Legacy.com AJC obituaries | 9,942 | N/A (deceased) | N/A (deceased) |
| Frazer CMS funeral homes | 1,938 | N/A (deceased) | N/A (deceased) |
| Church staff directories | ~311 | Some | Mostly none |
| Other (MLM/hot lists) | ~80 | Some | 23 total |

**Consequences:**
- Phone-based outreach is the only viable current channel for bulk targeting
- MSV/email enrichment on the 27K+ phone-verified NPI providers is the highest priority
- No new bulk sources are needed — the bottleneck is enrichment, not discovery

## NPI Crawl Completion

All 85+ Atlanta metro cities have been NPI-crawled across 12+ taxonomy categories:

- **Taxonomies:** physician, chiropractor, massage therapist, acupuncturist, nutritionist, dietitian, nurse practitioner, physical therapist, occupational therapist, social worker, psychologist, pharmacist
- **Total API calls:** ~1,200 (85 cities × ~14 taxonomies)
- **Delay:** 0.15s between calls = ~3 minutes total
- **Yield:** ~33,100 raw → 21,771 wellness-adjacent → 13,602 unique after phone dedup
- **Pipeline status:** All inserted with `source='npi_atlanta_{city}'`, `lead_score=65`, `status='suspect'`

**Do not re-crawl.** The source is exhausted for individual providers. Future NPI work should target other metros.

## Church Directory Status

Confirmed 90%+ JS-rendered (Squarespace/React) across 15+ Atlanta-area churches attempted. Standard curl + HTML extraction yields zero visible content.

**Exception — St. Luke's Atlanta:** The `grep -oaP` technique (see `lead-finding-free-sources/references/js-obfuscated-email-extraction.md`) extracted 24 emails from the JS hydration data, including personal staff emails and personal Gmail addresses. This technique works on any JS-rendered page that embeds contact data in React hydration chunks.

## What to Do Next

1. **Activate MSV email enrichment** on the 27K+ phone-verified NPI providers
2. **Phone-based outreach** is the current working channel — the NPI providers all have verified phones
3. **Do NOT add more raw bulk sources** — the pipeline is well-populated; the bottleneck is converting phone-only leads to email-contacted leads
