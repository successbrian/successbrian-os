# Hardened MSV Worker Pattern

This reference documents the proven pattern for building a real-time, Cloudflare‑bypassing scraper for MenStoppingViolence.org (MSV) that integrates with the existing enrichment pipeline on K11‑ALPHA.

## Core Components

1. **Playwright + Stealth**
   - Use `playwright.async_api` to launch a headless Chromium instance.
   - Apply the `stealth.min.js` init script to hide automation flags (`navigator.webdriver`, etc.).
   - Rotate user‑agents from a predefined list to avoid fingerprinting.

2. **Proxy Rotation (optional but recommended)**
   - Set `MSV_PROXY_LIST` environment variable with a comma‑separated list of proxies in the format `host:port[:user:pass]`.
   - Pick a random proxy for each browser context.
   - If no proxies are available, run without proxy (may increase challenge rate).

3. **Batch‑Oriented Worker**
   - Workers claim a batch of pending tasks (`msv_lookup_hardened`) using `FOR UPDATE SKIP LOCKED`.
   - One browser instance is launched per batch (not per task) to amortize startup cost.
   - A fresh browser context is created for each batch to avoid IP‑based rate limits.
   - After processing the batch, the context and browser are closed.

4. **Task Payload Handling**
   - The `prompt_data` column in `people.tasks` may be a JSONB object or plain text.
   - Workers check the type:
     - If `str`, attempt `json.loads`; on failure, treat as empty dict.
     - If `dict`, use directly.
   - Extract `first_name` and `last_name`; skip if missing.

5. **Profile Extraction**
   - Navigate to `https://www.menstoppingviolence.org/search?name=<first>%20<last>`.
   - Wait for the main profile selector (`h1`, `.profile-name`, or `#profile`).
   - If a Cloudflare challenge page appears (text “Checking your browser before accessing”), wait for it to solve via `page.wait_for_function`.
   - Extract:
     - Name (split into first/last).
     - Address fields (Street, City, State, ZIP) via label‑value pairs.
     - Phones from `a[href^="tel:"]` (digits only).
     - Emails from `a[href^="mailto:"]`.
     - Relatives from a section labeled “Relative” (list items).
   - Store raw JSON (URL, title, HTML) for audit.

6. **Enrichment Persistence**
   - Pass the extracted lists to the shared `_update_people_enrichment(conn, person_id, phones, emails, addresses, relatives, raw_json)` helper.
   - **Important**: The helper has been updated to upsert by `(first_name, last_name)` rather than updating by `person_id`. It now:
     1. Looks up the name for the given `person_id`
     2. Performs an `INSERT ... ON CONFLICT (first_name, last_name) DO UPDATE` to merge enrichment data into the canonical row for that name
     3. Returns the canonical `person_id` (which may be different from the input if duplicates existed)
   - The helper automatically writes the source marker `"msv_source": "msv_hardened"` into `extra_data` as part of the enrichment JSON.
   - No separate UPDATE statement is needed; the source marker is included in the enrichment payload.

7. **Error Handling & Retries**
   - Retry profile fetch up to `MSV_MAX_RETRIES` (default 4) with exponential back‑off (`REQUEST_DELAY * attempt`).
   - On final failure, mark the task as `not_found`.
   - Any unexpected exception logs the trace and continues the loop after a short sleep.

8. **Resource Cleanup**
   - Always close the Playwright context and browser in a `finally` block.
   - Always close the psycopg2 connection (or return it to the pool) in a `finally` block.
   - Use `await asyncio.sleep(SLEEP_IDLE)` when no pending tasks are found.

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MSV_PROXY_LIST` | Comma‑separated proxy list (e.g., `host:port,user:pass`) | empty |
| `MSV_REQUEST_DELAY` | Base delay between retries (seconds) | 2.0 |
| `MSV_MAX_RETRIES` | Max retry attempts per profile | 4 |
| `MSV_BATCH_SIZE` | Number of tasks claimed per worker loop | 32 |
| `MSV_SLEEP_IDLE` | Sleep time when no pending tasks (seconds) | 5.0 |
| `MSV_HEADLESS` | Run browser in headless mode (`true`/`false`) | true |
| `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD` | Standard PostgreSQL connection (point to PgBouncer at 6432) | as per environment |

## Verification

After running workers for a few minutes, check:

```sql
-- New source marker appears
SELECT count(*) FROM people.people WHERE extra_data->>'msv_source' = 'msv_hardened';

-- Task queue moving
SELECT status, count(*) FROM people.tasks WHERE task_type = 'msv_lookup_hardened' GROUP BY status;
```

## Source File

The actual implementation lives at:
`/home/people_enricher/scrapers/msv_hardened/msv_hardened_scraper.py`

This pattern can be copied for other real‑time scrapers (Holehe, Vera, etc.) by changing the URL, extraction logic, and task type.

---
*Reference generated from session learnings on 2026‑09‑05.*