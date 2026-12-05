# Aug 22, 2026 Night Cycle — Fresno NPI Edge Taxonomy Discovery

## Cycle Overview
- **Date:** August 22, 2026 (night)
- **Agent:** oliabo-nashville
- **Source/Pipeline:** nashville_search / oliabo_nashville
- **Event:** Dream Big Fresno (Aug 15, 2026)
- **Territory:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford

## NPI API Discovery

| Metric | Value |
|--------|-------|
| Edge taxonomies tested | 78 |
| Cities | 6 (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) |
| Total API calls (tax×city) | 468 |
| Candidates fetched | 16,100 |
| Duplicates (existing NPI) | 12,058 |
| API errors (empty results) | 257 |
| **New leads discovered** | **4,042** |
| Dedup rate | 74.9% |

## New Leads by City

| City | New Leads |
|------|-----------|
| Fresno | 1,708 |
| Visalia | 1,039 |
| Madera | 387 |
| Clovis | 335 |
| Hanford | 333 |
| Tulare | 240 |

## Top Occupations (New Leads)

| Occupation | Count |
|-----------|-------|
| Counselor, Addiction (Substance Use Disorder) | 846 |
| Counselor, Mental Health | 595 |
| Counselor | 337 |
| Social Worker, Clinical | 293 |
| Nurse Practitioner, Family | 252 |
| Physical Therapist | 181 |
| Social Worker | 154 |
| Physician Assistant | 129 |
| Nurse Practitioner | 105 |
| Occupational Therapist | 100 |

## Insert Verification

| Object | Rows Inserted |
|--------|--------------|
| people.people | 4,042 |
| people.pipelines (oliabo_nashville) | 4,042 |
| people.phones (npi_location) | 4,042 |
| NPI in extra_data | 4,042 (100%) |

## Pipeline State After Cycle

| Metric | Value |
|--------|-------|
| Pipeline total (oliabo_nashville) | 751,860 |
| Fresno metro in pipeline | 733,361 |
| Email-verified | 107,995 |
| High-score (≥50) Fresno metro | 114,592 |
| Wellness leads | 32,639 |
| MLM leads | 0 |

## Key Fixes Applied

1. **`desc` None pitfall:** `txns[0].get("desc", fallback)` returns None when key exists with null value. Fix: `(txns[0].get("desc") or fallback)`.
2. **MAX_PAGES=20 pagination cap:** Prevents hang on large taxonomies (e.g. "physician" returns 1000s of pages without limit).
3. **NPI number dedup:** Pre-loaded 9,952 existing NPI numbers, deduped in Python before DB insert.
4. **curl text=True fix:** Removed `.encode()` when passing payload to `subprocess.run(input=..., text=True)` — passing bytes with `text=True` causes TypeError.
5. **ALL CAPS names:** `.title()` conversion on NPI first/last names.

## Report Delivery

| Channel | Status |
|---------|--------|
| agent_reports INSERT | ✅ INSERT 0 1 (id=1575) |
| A2A hub → altair | ✅ sent: true, delivery: queue |
| A2A hub → meghan-alpha | ✅ sent: true, delivery: queue |

## Sources Blocked (Cron Mode)

SearXNG, DuckDuckGo, Google (captcha), Chamber directories, MLM finder pages, Craigslist (Cloudflare), Instagram API (schema error), LinkedIn (JS-rendered) — all return empty/JS-rendered/no results in cron mode.