# NPI Phone Dedup & Connection Patterns

## Source: Atlanta Metro NPI Crawl (Jul 7, 2026)

## Phone-Dedup: Why It's Necessary

The NPI Registry API returns the **same provider** under multiple taxonomy categories. For example, one nurse practitioner may appear under:
- "Nurse Practitioner, Family"
- "Nurse Practitioner, Primary Care"

Since `people.people` has NO unique constraint suitable for dedup, `ON CONFLICT DO NOTHING` in execute_values does nothing — every row gets inserted, creating thousands of duplicates.

### The Fix: Pre-Filter by Phone

```python
seen_phones = set()
unique_providers = []
for p in all_providers:
    phone = p.get("phone", "")
    if phone and phone in seen_phones:
        continue  # Same provider seen under different taxonomy
    if phone:
        seen_phones.add(phone)
    unique_providers.append(p)
```

**Result:** 21,771 wellness-adjacent NPI providers → 13,602 unique after phone dedup (8,169 duplicates removed). Only providers without phones (extremely rare — 1 out of 21,771) could still have duplicate entries.

## Connection Pattern: Dual-Database Insert

NPI leads must go to **both** databases, but each requires a different auth method:

### people_unified (local socket — no password)

```python
conn = psycopg2.connect(
    host="/var/run/postgresql",
    user="successbrian",
    dbname="people_unified"
)
```

- Works for `people.people` table
- `psycopg2.extras.execute_values` with `page_size=500` is reliable
- 500 rows/batch, 54 batches of 13,602 in ~3 seconds

### ecosystem_central (TCP — password required)

```python
conn = psycopg2.connect(
    host="127.0.0.1",
    port=5432,
    user="memory_writer",
    password="Mem0ry_Wr1t3!2026",
    dbname="ecosystem_central"
)
```

- **Required** for `lead_scraper.oliabo_leads` — `successbrian` via local socket gets `InsufficientPrivilege`
- Use individual `cur.execute()` per row with `ON CONFLICT (id) DO NOTHING`
- Batch with manual loop (200 rows at a time) — `execute_values` didn't work reliably for oliabo_leads

## Schema Gotcha: No `state` Column on oliabo_leads

```sql
-- This FAILS:
SELECT * FROM lead_scraper.oliabo_leads WHERE state = 'GA';
-- ERROR: column "state" does not exist

-- This WORKS:
SELECT * FROM lead_scraper.oliabo_leads WHERE city ILIKE 'atlanta%';
```

Location partitioning is by `city` column only. There is no `state`, `country`, or `region` column on `oliabo_leads`. Metadata like region/country goes into the `metadata` jsonb column.

## Metro City Crawl Strategy

For a city-wide NPI scrape, iterate a list of metro cities × taxonomy categories:

```python
CITIES = ["Atlanta", "Alpharetta", "Marietta", ...]  # 78 cities
TAXONOMIES = ["physician", "chiropractor", "massage therapist", ...]  # 16 categories

all_providers = []
for city in CITIES:
    for tax in TAXONOMIES:
        results = fetch_npi(city, tax)  # API call with 0.15s delay
        # Extract providers, match by city, append to all_providers
```

**Scaling numbers (Atlanta metro):**
- 78 cities × 16 taxonomies = 1,248 API calls
- 0.15s delay between calls = ~3 minutes total
- 24,846 raw providers found
- 21,771 wellness-adjacent after filtering
- 13,602 unique after phone dedup

### Rate Limiting
- ~1,000 queries/day per IP
- 0.15s delay between calls is comfortable at this scale
- 1,248 calls in ~3 min used ~12.5% of daily budget
- For larger metros (NYC, LA), consider splitting across multiple days

## Legacy.com AJC Newspaper Sitemap

**Confirmed working** (Jul 7, 2026):
```
https://www.legacy.com/obituaries/atlanta/obituary-sitemap.xml
```

- 10,000 entries
- Same format as Tennessean: `<loc>` + `<lastmod>` only, NO `<news:title>`
- Name extraction from URL path: `/name/david-levine-obituary?id=61897491` → split on `-obituary`, capitalize hyphens

### Name Extraction Pattern

```python
# URL slug: david-levine-obituary?id=61897491
slug = url.split('/name/')[1]            # "david-levine-obituary?id=61897491"
slug = slug.split('-obituary')[0]        # "david-levine"
name = ' '.join(w.capitalize() for w in slug.split('-'))  # "David Levine"
```

### Obituary Status Handling

All AJC newspaper obituaries are **deceased individuals**. Insert them with `status='deceased'` to prevent email outreach:

```sql
UPDATE lead_scraper.oliabo_leads 
SET status = 'deceased',
    notes = COALESCE(notes, '') || ' | DECEASED - do not contact'
WHERE source = 'legacy_ajc_obituary' AND status = 'pending';
```

The `email-quality-manager.py` ingest skips `status='deceased'` records, and `email-send-scheduler.py` excludes them from scheduling. Both guardrails fire on the `oliabo_leads` table.
