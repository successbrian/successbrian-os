# Organization Enrichment Pipeline from Qwen 3.6 Output (Aug 29, 2026)
Building on successful Qwen 3.6 task processing, create an automated organization enrichment pipeline:

## 1. Seed Generation (run every 20-30 min via cron or daemon)
```sql
WITH recent AS (
  SELECT
    (result_data->>'company') AS company,
    (result_data->>'city')    AS city,
    (result_data->>'state')   AS state
  FROM people.tasks
  WHERE task_type = 'qwen3.6_task'
    AND status = 'done'
    AND completed_at > NOW() - INTERVAL '4 hours'
    AND result_data IS NOT NULL
    AND result_data->>'company' IS NOT NULL
    AND TRIM(result_data->>'company') <> ''
)
SELECT DISTINCT company, city, state FROM recent;
```
For each row, generate SearXNG queries:
- `"company name"`
- `"company name" site:linkedin.com`
- `"company name" news`
- `"company name" crunchbase`
- `"company name" "about us"` or `"company name" contact`
Insert into `searxng_search_queue` with `search_type='organization'`, priority=5, source_group='qwen36_org_seed'.

## 2. Processing
Existing `searxng_processor_daemon.py` handles `search_type='organization'` and writes to `people.organizations`.

## 3. Organization Parser (update/insert)
From SearXNG results (title, snippet, URL, raw HTML):
- name: exact match or page title
- website: first result URL if looks like a domain
- industry/description: from snippets or JSON-LD
- city/state: from seed or re-extract
- source: `'searxng_org_enrich'`
- lead_score: base + boost for website, LinkedIn, etc.
- tags: e.g. `['real_estate','florida','linkedin_found']`
- primary_email/phone: Vera-style extractors on fetched pages
- extra_data (JSONB): store:
  * `linkedin_url`
  * `news_articles` (list of {title,url,date})
  * `crunchbase_url`
  * `employee_count_estimate`
  * `stock_ticker`, `exchange`
  * `revenue_estimate`

## 4. Linking People to Organizations
- Add `organization_id` to `people.person_tags` (tag format `org:<org_id>`) OR
- Store `organization_ids` array in `people.extra_data`.

## 5. Follow‑up Enrichment
After organization rows exist, seed additional searches:
- Employee LinkedIn: `"company name" site:linkedin.com/in/`
- Recent news: `"company name" news after:YYYY-MM-DD`
- Social media (Facebook, Twitter)
- SEC filings if public
- Employee count estimators (Zoominfo, Bloomberg)

## Verification
- Monitor `searxng_search_queue` for organization seeds.
- Check `searxng_processor_daemon.py` logs.
- Query `people.organizations` for website, industry, extra_data.
- Validate links via `person_tags` or extra_data.
- Target throughput: 10‑20 org enrichments/hr depending on volume.

## Notes
- Reuses existing SearXNG infrastructure and Kilocode models.
- No new external API costs.
- Builds a self‑reinforcing lead enrichment graph.