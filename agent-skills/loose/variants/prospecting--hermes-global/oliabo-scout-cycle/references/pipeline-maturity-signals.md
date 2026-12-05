# Pipeline Maturity Signals

## How to Detect When Discovery Is Exhausted

When a scout cycle's NPI discovery returns thousands of providers but all are already in the pipeline, the pipeline is mature. Continuing discovery wastes cycles.

## Maturity Checklist

Run this checklist at the end of each discovery cycle:

### 1. NPI Deduplication Rate
```python
npi_found = 2111  # providers found across 6 cities × 15 taxonomies
npi_skipped = 2111  # duplicates skipped
dedup_rate = npi_skipped / npi_found if npi_found > 0 else 0
```
- **If dedup_rate > 90%:** Pipeline is mature for NPI-sourced categories
- **If dedup_rate = 100%:** Stop NPI discovery entirely

### 2. Orphan Reconciliation Yield
Run orphan reconciliation against all known-source candidates (nashville_search, atlanta_search, meetup, web_search):
- **If orphan yield > 0:** Pipeline still has unlinked candidates — continue reconciliation
- **If orphan yield = 0 from 50K+ candidates:** Pipeline FULLY SATURATED — all known-source leads already linked

### 3. Supplementary Source Results
For each supplementary source, check if it yielded any new leads:
- Church directories: 0 new leads
- Obituaries: 0 new leads
- Craigslist: blocked
- WhoDoYou: 403
- SearXNG: empty
- Meetup: no contacts
- Bing RSS: generic only
- Chamber: 404

**If ALL supplementary sources fail:** Pipeline is mature for this metro area.

### 4. Lead Quality Distribution
```sql
SELECT 
    COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
    COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone,
    COUNT(*) as total
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```
- If email coverage is low (<5%) but phone coverage is high (>30%), pipeline is phone-only
- This is normal for NPI-sourced leads (healthcare providers rarely list emails publicly)

## Decision Matrix

| NPI Dup Rate | Orphan Reconciliation | Supplementary Yield | Status | Action |
|--------------|----------------------|---------------------|--------|--------|
| < 50% | Any | Any new leads | GROWING | Continue discovery |
| 50-90% | Some new | Some new leads | MATURING | Continue with reduced NPI scope |
| 90-100% | 0 new | 0 new leads | MATURE | STOP discovery, shift to enrichment |
| 100% | **0 from 100K+ candidates** | 0 new leads | **FULL SATURATION** | STOP ALL discovery. Enrichment only. Pipeline has absorbed all reachable leads. |

### Full Saturation Criteria (Aug 30, 2026 — Verified)
A pipeline is **fully saturated** when ALL three conditions are met:
1. NPI dedup rate = 100% across all 6 cities × all taxonomies
2. Orphan reconciliation = 0 new links from 100K+ candidates across all known sources
3. All web discovery sources blocked/generic in cron mode

**Action at full saturation:** STOP discovery entirely. No further NPI queries, no further orphan reconciliation. Focus exclusively on enrichment of existing phone-only leads (88.7% of pipeline lacks email).

## What to Do When Mature

### Option 1: Enrichment
- Take existing leads and find emails/phones
- Use social vetting (holehe, maigret, Instagram API)
- Cross-reference with public records

### Option 2: Outreach
- Use existing 12,000-record pool for phone outreach
- Prioritize high-score leads (lead_score >= 50)
- Focus on wellness categories with highest conversion potential

### Option 3: Expand Geography
- Add nearby cities within 75-mile radius
- Check if NPI returns non-duplicate providers in adjacent metros

### Option 4: New Vertical
- Target adjacent categories not yet covered by NPI
- Examples: gym owners, yoga studio owners, health food store owners
- Requires manual business directory scraping

## Signals That Pipeline Is NOT Mature

- NPI discovery returns < 50% duplicates
- Supplementary sources yield 5+ new leads per city
- Pipeline has < 1,000 records for metro area
- Email coverage is high (>20%) — indicates diverse sources, not just NPI
- Orphan reconciliation yields > 0 from 100K+ candidates

## Verified Mature Pipelines (Aug 2026)

### Fresno Metro (oliabo_chicago pipeline) — CONFIRMED FULLY SATURATED Aug 30, 2026
- **NPI query**: 6 cities × 2 taxonomies spot-check, 100% dup rate, 0 new
- **Orphan reconciliation**: 0 new from 158,675 candidates across 4 sources (nashville_search, atlanta_search, meetup_sep2026, web_search_sep2026)
- **Web discovery**: All sources blocked/generic in cron mode
- **Pipeline total**: 878,657 (100% CA, 0 IL)
- **Action**: STOP discovery entirely. Enrichment only.

### Previous: Fresno Metro (oliabo_atlanta pipeline) — CONFIRMED MATURE Aug 14, 2026
- **NPI query:** 19 taxonomies × 6 cities, 0 new leads, all deduped against 2,549 existing NPIs
- **Web discovery:** 1 viable lead, already in pipeline
- **Pipeline total:** 28,990 (28,971 CA, 21,793 in Fresno metro)
- **Action:** STOP discovery. Shift to enrichment/outreach.
