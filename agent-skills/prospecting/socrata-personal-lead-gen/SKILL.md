---
name: socrata-personal-lead-gen
category: prospecting
description: Extract leads from Socrata person-name/email datasets.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Socrata Personal Lead Generation

Generate qualified leads (full_name + real email) from public Socrata open data datasets that publish person-name and email fields (e.g., licensing boards, childcare provider registries, professional boards). This skill covers the end-to-end workflow: dataset discovery, API extraction, validation, business-name poison guard, and insertion into `ecosystem_central.lead_scraper.oliabo_leads` with hardened dedup guards.

## When to Use
- You need to scrape leads from government open data portals (data.texas.gov, data.vermont.gov, data.cityofchicago.org, etc.) where the dataset contains distinct fields for a person's first/last name (or full name) and an email address.
- The dataset is known to have a high rate of real personal emails (typically 70-100% for licensing boards, childcare registries, etc.).
- You want to insert leads with source tag `general-scout:licensing-board` (or similar) and benefit from the existing DB trigger that enforces:
  1. Business-name poison guard (silently skips LLC|INC|CORP|... patterns).
  2. Duplicate (full_name, email) guard.
  3. Cross-join guard (silently skips emails already mapped to a different full_name).

## Step‑by‑Step Workflow

### 0. Dataset Discovery via Socrata Catalog API (Critical First Step)

Before extracting leads, you must first discover relevant datasets using the Socrata Catalog API:

- **Endpoint**: `https://data.socrata.com/api/catalog/v1`
- **Required Parameter**: `search_context=datasets` (omitting this causes 404 errors)
- **Example Query**:
  ```
  https://data.socrata.com/api/catalog/v1?q=short+term+rental+license+owner+email&limit=20&search_context=datasets
  ```
- **Query Terms** (use URL-encoded spaces as `+`):
  - `short+term+rental+license+owner+email` → STR permits
  - `short+term+rental+permit+applicant+email` → STR applications  
  - `vacation+rental+license+owner+email` → vacation rentals
  - `transient+occupancy+tax+permit` → tourism permits
  - `lodging+business+license+owner+email` → lodging licenses
  - `notary+commission+license+email` → notary directories
  - `real+estate+salesperson+license+first+name+last+name` → real estate boards
  - `professional+license+first+name+last+name` → professional boards
  - `contractor+license+first+name+last+name` → contractor boards

🔑 **Critical Fix**: The `search_context=datasets` parameter MUST be included in all catalog API requests. Omitting this parameter results in HTTP 404 errors and zero dataset discovery, as observed in live system checks (Sep 2026).

### 1. Identify a target dataset  
   - Look for Socrata endpoints (usually `https://<domain>/resource/<dataset_id>.json`).  
   - Verify via the dataset’s metadata that it includes:
     - A name field (could be split into first/last or a single full_name field).  
     - An email field.  
   - Prefer datasets that explicitly label the email as belonging to an individual (e.g., `administrator_director_name`, `provider_name`, `contact_first_name`/`contact_last_name`).

2. **Construct the API query**  
   - Use `$select` to pull only the fields you need (reduces bandwidth).  
   - Use `$where` to filter out rows where email is NULL (if the API supports it).  
   - Use `$limit` and `$offset` for pagination (Socrata max limit per request is 50,000 rows).  
   - Example:  
     ```
     https://data.texas.gov/resource/bc5r-88dy.json?\
       $select=administrator_director_name,email_address&\
       $where=email_address IS NOT NULL&\
       $limit=50000&\
       $offset=0
     ```

3. **Fetch all rows**  
   - Loop over offsets until a request returns fewer than the limit (or zero rows).  
   - Apply a small delay between requests (e.g., 0.3‑0.5 seconds) to be polite to the API.  
   - Handle HTTP errors (e.g., 400 Bad Request) by logging and skipping that dataset –‑ often caused by typos in field names (see Pitfalls).  
   - Parse the JSON response; each row is an object with the selected fields.

4. **Extract and normalize the lead**  
   - **Name**: If first and last are separate fields, concatenate as `"${first} ${last}"`. Trim whitespace.  
   - **Email**: Lowercase, trim, strip trailing punctuation (.,).  
   - **Validate email**: Must match RFC‑5322‑like pattern and have a domain in a whitelist of personal domains *only if* you are using the podcast method. For licensing‑board sources, accept any valid email domain but still filter out obvious role‑based prefixes (info, admin, support, etc.).  
   - **Business‑name poison guard**: Reject if the full name matches the regex:  
     `\b(?:LLC|INC|CORP|CORPORATION|LTD|LLP|COMPANY|CO\b|P\.?C\.?|PLLC|PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES)\b|&` (case‑insensitive).  
   - Skip any lead that fails any of the above checks.

5. **Dedup in‑memory (optional but recommended)**  
   - Keep a set of seen emails and a set of seen `(full_name, email)` pairs within the current batch to avoid inserting duplicates that the DB guard would later drop.

6. **Insert into `oliabo_leads`**  
   - Use a temporary staging table or a batched `INSERT … SELECT` with `NOT EXISTS` checks to respect the DB trigger’s dedup logic.  
   - The insert statement should include:  
     `full_name`, `email`, `source` (e.g., `general-scout:licensing-board:<label>`), `source_url` (the dataset URL), `created_at` (`NOW()`), and any additional columns you wish to populate (city, state, metadata, etc.).  
   - Commit after each batch (e.g., 200‑500 rows) to avoid long transactions.

7. **Verify insertion**  
   - After each batch, check `cur.rowcount` to see how many rows were actually inserted (the DB guard will filter out duplicates and business names).  
   - Log the count per dataset and cumulative totals.

## Pitfalls & How to Avoid Them

- **HTTP 400 Bad Request**  
  Often caused by a typo in the field name (e.g., `sitcontactlastname` missing an 't').  
  **Fix**: Double‑check the exact field names from the dataset’s metadata (via `https://<domain>/resource/<dataset_id>.json?$limit=0` to see column names). If a dataset repeatedly 400s, skip it and note the issue in a references file.

- **HTTP 404 Not Found from Catalog API**  
  **Fix**: Always include `search_context=datasets` parameter in Socrata Catalog API requests. Omitting this parameter causes 404 errors and zero dataset discovery.

- **Pagination limits**  
  Socrata caps `$limit` at 50,000. If a dataset has more rows, you must paginate with `$offset`.  
  **Fix**: Loop until the returned count is less than the limit; never assume a single request gets all rows.

- **Mixed‑case or extra spaces in names**  
  Some sources store names in ALL CAPS or with leading/trailing spaces.  
  **Fix**: Trim and apply a consistent case (e.g., title case) if desired for readability, but keep the original for dedup purposes.

- **Email fields that contain non‑email strings**  
  Occasionally the email column holds phone numbers or notes.  
  **Fix**: Apply a strict email regex; if the value does not match, treat it as missing.

- **Over‑aggressive rate limiting**  
  Some Socrata endpoints return 429 Too Many Requests if you hammer them.  
  **Fix**: Increase the delay between requests (e.g., to 1 second) and retry with exponential backoff if needed.

- **Business‑name false positives**  
  A person’s name might legitimately contain a word like “John” (not a business) but the regex could match if not careful.  
  **Fix**: The regex uses word boundaries (`\b`) and only matches the listed tokens as whole words; it will not match “Johnston” because “John” is not a whole word token. Test on sample data.

## Verification

After a run, you can verify insertion with:

```sql
SELECT COUNT(*) AS inserted,
       MAX(created_at) AS latest
FROM lead_scraper.oliabo_leads
WHERE source = 'general-scout:licensing-board:<label>'
  AND created_at >= NOW() - INTERVAL '1 hour';
```

Replace `<label>` with the dataset‑specific tag you used (e.g., `tx-cacfp-center-8rqi`).

## References

- `references/socrata-datasets-used-2026-08-28.md` – list of the specific Socrata datasets processed in the 2026‑08‑28 session, including field names and row counts.
- `templates/socrata-lead-insert.sql` – a parameter‑ized SQL template for batch inserting leads with the required columns.
- `scripts/verify_socrata_dataset.py` – a helper script that pulls the first row of a dataset to confirm field names and email presence.
- `scripts/socrata_discover_and_ingest.py` – the discovery script that identifies new Socrata datasets via the Catalog API (includes the critical `search_context=datasets` fix).

## Notes

- This skill is intentionally **source‑agnostic**: the same workflow works for any Socrata dataset that satisfies the person‑name + email contract.  
- When adding a new dataset, create a new label (e.g., `tx-cacfp-center-<id>`) and document it in the references file so future runs know which sources have been tapped.  
- The hardened dedup guard in the DB means you can safely re‑run the same dataset without creating duplicates; however, to minimize unnecessary API calls, keep a record of the highest `offset` you have successfully processed (a simple checkpoint file).  
- **Remember**: The `search_context=datasets` parameter is non‑optional for dataset discovery via the Socrata Catalog API. Its absence was a live-system issue causing zero dataset discovery (Sep 2026).