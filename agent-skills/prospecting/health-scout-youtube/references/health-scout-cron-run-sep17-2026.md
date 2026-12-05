# Health Scout — Cron Run September 17, 2026

## Summary
Searched iTunes API for GLP-1/blood sugar/inflammation/health podcasts, scraped RSS feeds for emails, and inserted 6 new prospects (4 new people + 2 existing persons with new emails) into `people_unified.people`.

**Total inserts:** 6 prospects
- **New people:** Nikki Yelton, Shannon Ritchey
- **Existing + new emails:** Kara Fitzgerald, Dr. Jolene Brighten, Dr. Tyna Moore, Sheri Bullock

## iTunes Search Query Terms (Proven Yield)
These terms produced fresh leads on Sep 17, 2026:
- `GLP-1 weight loss podcast`
- `blood sugar health podcast`
- `insulin resistance podcast`
- `inflammation weight loss doctor`
- `GLP-1 nutritionist podcast`
- `semaglutide doctor`

## RSS Email Extraction (Working Pattern)
```bash
# Extract emails from RSS feed, filter to clean domains only
grep -oiE '[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,8}' feed.xml \
  | grep -vE '@megaphone|@stitcher|@spotify|@apple|@google|@youtube|@instagram|@facebook|@twitter|@linkedin|@soundcloud|@buzzsprout|@libsyn|@anchor|@captivate|@feedburner' \
  | sort -u
```

## Critical 3-Step psql Insert Pattern (Cron-Safe)
This pattern works reliably in cron mode with instant (<1s) responses:

```bash
# Step 1: Insert person, get ID
psql -h 127.0.0.1 -U successbrian -d people_unified -t -A -c \
  "INSERT INTO people.people (first_name,last_name,source,tags,status) \
   VALUES ('First','Last','health-scout',ARRAY['health','GLP-1'],'new') \
   ON CONFLICT DO NOTHING RETURNING id;"

# Step 2: Get existing or new person ID
psql -h 127.0.0.1 -U successbrian -d people_unified -t -A -c \
  "SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' LIMIT 1;"

# Step 3: Insert email
psql -h 127.0.0.1 -U successbrian -d people_unified -c \
  "INSERT INTO people.emails (person_id,email,source) \
   VALUES (ID,'email@example.com','health-scout') ON CONFLICT DO NOTHING;"
```

**Key:** Use `-h 127.0.0.1` (NOT `-h /var/run/postgresql`) in cron mode. Set `PGPASSWORD` env var.

## DB Deduplication Results
Health-scout emails: 2552 → 2559 (+7)
Health-scout people: 2837 → 2839 (+2 new)

## RSS Artifact Warning (Sep 17)
RSS feeds contain HTML artifacts in `<description>` blocks. After extracting emails with regex, filter out:
- Emails with TLD followed by text (e.g., `domain.comPodcast`, `domain.coDISCLAIM`)
- Asset filenames matching email pattern
- Brand/placeholder emails (`yourname@email.com`, `user@domain.com`)

## Saturation Note
Apple Podcasts niche terms are FULLY SATURATED as of Sep 16, 2026. Re-running the same 15 terms yields 0 new leads. Fall back to HN Show HN → GitHub or extend with 12 fresh terms (see Sep 16 findings).

---
*Source: Cron job execution, verified against DB direct query*
*Connection: psql -h 127.0.0.1 (cron-safe)*