# Licensing Board Method Improvements (Sep 2026)

## Checkpointing and Resilience
- The script now fetches all datasets with **no open DB connection** to avoid idle connection timeouts.
- Fetched leads are checkpointed to a JSONL file (`gs_licensing_checkpoint.json`) for crash recovery.
- On restart, the script resumes from the checkpoint, skipping re-fetch.
- After processing, a **fresh DB connection** is opened solely for the insert operation.
- The insert uses `execute_values` staging + a single `NOT EXISTS` dedup insert for efficiency.
- Insert is retried up to 3x with a fresh connection each time on transient failures.
- Checkpoint file is cleared after successful insert.

## Substring Matching Fix (Email Validation)
- Previously, `_valid_email` used `any(bad in email_lower for bad in BAD_EMAIL_HOST_DOMAINS)`.
- This caused false positives: e.g., `john@apple.com` was blocked because `'apple.co'` appears as a substring.
- Fixed by changing to exact domain or subdomain match:
  ```python
  if any(domain == h or domain.endswith('.' + h) for h in BAD_EMAIL_HOST_DOMAINS):
      return False
  ```
- This correctly allows `@apple.com` while blocking `@apple.co` and `@mail.apple.co`.

## Deduplication Guard
- Insert uses two-layer `NOT EXISTS`:
  1. `WHERE NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE email = %s)`
  2. `AND NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE full_name = %s AND email = %s)`
- This prevents duplicate emails and prevents the same email from being associated with different names.

## Rate Limiting
- Socrata requests: `REQUEST_DELAY = 0.3` seconds between paginated requests.
- iTunes requests: `SEARCH_DELAY = 0.5`, `FEED_DELAY = 0.3`.

## Verification
- After each run, confirm new rows have `source = 'general-scout:licensing-board'`.
- Ensure no duplicate emails: `SELECT email, COUNT(*) FROM lead_scraper.oliabo_leads GROUP BY email HAVING COUNT(*) > 1`.
- Spot-check a sample for valid person-name format and real email domain.