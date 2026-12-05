# AI Services Pipeline Audit — Sep 2026

Audited 2026-09-09. Result: the cron reports `last_status: ok` every 8h, but the pipeline produces a shell — real company names, fake scores.

## What works
- Discovery (`discover_companies_fixed.py`): pulled 57 real companies from HN "Who is hiring" (neuralink, gitlab, fanduel, instacart, atlassian, brex, linear, intercom, adyen, wealthfront, ...).
- Ideal client profile + scoring model (in SKILL.md) are sound.

## What's broken (5 findings)

1. **AI-need signal is dead.** HN "Who is hiring" comments are "Company | Role | Location" one-liners with no job descriptions. `admin_ratio` / `ai_keyword_ratio` need real job text, so every company lands at `ai_need_score = 0` (the 0.5 weight). All 57 live companies scored 0. Fix: wire a real job-description source (Indeed / RemoteOK / LinkedIn scrape).

2. **Enrichment fabricates defaults, not data.** `enrich_company_target_fit.sh` fills missing fields with placeholders — 50 employees, $10M revenue, "Series A", city/state "Unknown". These are guesses, not intel; every company gets identical fake numbers and falsely looks like an ideal target.

3. **Fabricated defaults block re-enrichment.** The enrich WHERE clause is "enrich where these fields IS NULL". Once "Unknown" / 50 / $10M / Series A are written, the fields are non-NULL, so the script treats the row as done and never re-processes it. To re-run on a corrected pipeline, reset fake values to NULL first.

4. **`first_seen >= now - 1 day` filter skips everything older than 24h.** Companies not enriched within 24h of discovery are permanently skipped.

5. **Test data pollutes ranked output.** A verification run left placeholder rows (Acme Corp, Beta LLC, Gamma Inc, Delta Solutions, Epsilon Systems) with `source_board='test_data'`, which rose to the top as "ideal targets". Filter `source_board != 'test_data'` before trusting output; clean with `DELETE FROM companies WHERE source_board='test_data'`.

## DB location gotcha
The `companies` table lives in SQLite, NOT PostgreSQL: `/home/successbrian/.hermes/profiles/altair/ecosystem_central.db`. Querying `public.companies` in the Postgres `ecosystem_central` DB returns "relation does not exist" — the AI-services data is in the SQLite file.

## Bottom line
The 57 real company names are correct; the scores are not. The pipeline needs a real data source for BOTH the AI-need signal (job descriptions) and firmographics/location (not heuristics) before the ranked output is usable for outreach. The idea (sell AI services to AI-needy companies) is sound; only the data layer is unfinished.
