# STR License Registry & Professional Board Scraping (general-scout:licensing-board)

Pivot method for the `general-scout` cron prompt when podcast-rss returns 0% inserts
(database saturation). City/county SHORT-TERM-RENTAL license registries AND
professional licensing board directories published via Socrata-powered open data
APIs yield 80–100% real-name+email contacts.

## Socrata dataset discovery pattern

Most Socrata-powered portals expose a `/data.json` endpoint (CKAN-compatible)
listing every dataset with column names. This is the fastest way to find
datasets that have email fields:

```bash
# 1. Discover datasets on any Socrata portal
curl -s "https://data.texas.gov/data.json" | python3 -c "
import sys, json
data = json.loads(sys.stdin.read())
for d in data.get('dataset', []):
    t = d.get('title', '').lower()
    if any(kw in t for kw in ['notary', 'short term', 'contractor license']):
        print(f'  {d.get(\"identifier\",\"?\")} | {d.get(\"title\",\"?\")}')
"

# 2. Inspect column names for a specific dataset (fetch 2 rows)
curl -s "https://data.texas.gov/resource/gmd3-bnrd.json?$limit=2" | python3 -c "
import sys, json
d = json.loads(sys.stdin.read())
if d: print('Fields:', list(d[0].keys()))
"
```

**Key pitfall — field name mismatch:** the `$select` parameter is strict.
If you reference a non-existent column, the API returns HTTP 400. To discover
correct field names: fetch a sample WITHOUT `$select` (returns all columns),
inspect the keys, then use the correct name in subsequent queries. The NOLA
`2ei9-wqw2` dataset uses `owner` (not `license_holder_name`).

## Proven data sources

### STR licensing (Socrata-powered city/county registries)

| Portal | Dataset ID | Type | Name field | Email field | Approx records |
|---|---|---|---|---|---|
| data.nola.gov | `2ei9-wqw2` | Non-Commercial STR | `owner` | `operator_email` | 1,165 |
| data.nola.gov | `en36-xvxg` | STR Permit Apps | `contact_name` | `contact_email` | 38,679 |

### Professional licensing boards

| Portal | Dataset ID | Board | Name field | Email field | Approx records |
|---|---|---|---|---|---|
| data.texas.gov | `gmd3-bnrd` | Notary Public Commissions | `first_name`,`last_name` | `email_address` | 571,021 |
| data.oregon.gov | `m934-wp3t` | Notary Public Directory | `name_as_shown_on_your_notary` | `email_address` | 178 |
| data.illinois.gov | `kt5u-9dcu` | Asbestos Contractors | `contractor_name` | `email` | 151 |

### Cities verified but NOT useful (no email fields)

- `data.austintexas.gov/2fah-4p7e` — STR locations (case_number + address only)
- `data.seattle.gov/s7df-xba4` — STR license (IDs + addresses, no email)
- `data.nola.gov/ufdg-ajws` — Active STR Licenses (no email field)

## Socrata API pattern

```
GET https://<portal>/resource/<dataset_id>.json
  ?$limit=<N>         N ≤ 1000 (Socrata max)
  &$offset=<O>        paginate until empty response
  &$select=<cols>     project only needed columns (exact API names)
```

No API key required for public datasets.

## Email filtering

Accept ALL valid email domains (business emails are legitimate). Filter only
role-based/generic addresses:
```
SKIP_PREFIXES = {info, admin, support, contact, sales, noreply, no-reply,
                 press, hello, team, hq, office, postmaster, webmaster,
                 host, podcast, editor, reception, reservations, booking,
                 guest, experience, delivery, pickup, service, help}
```
Skip if the email local-part or its first dot-segment matches any SKIP_PREFIX.

## Script

`/home/successbrian/scripts/general_scout_licensing_str_scrape_0826.py`
- Source tag: `general-scout:licensing-board`
- `source_url` = `https://<portal>/resource/<dataset_id>`
- Dedup guard: per-email `WHERE NOT EXISTS` via temp-table bulk insert.

## Performance: bulk INSERT pattern

For large datasets (>500 leads), per-row INSERT with `WHERE NOT EXISTS` is
extremely slow and holds PG connections too long. Use a temp-table staging
approach:

```python
cur.execute("DROP TABLE IF EXISTS _gs_staging")
cur.execute("CREATE TEMP TABLE _gs_staging (full_name TEXT, email TEXT, source TEXT, source_url TEXT)")
cur.executemany("INSERT INTO _gs_staging VALUES (%s, %s, %s, %s)", leads)
conn.commit()
cur.execute("""
    INSERT INTO lead_scraper.oliabo_leads
        (full_name, email, source, source_url, created_at)
    SELECT s.full_name, s.email, s.source, s.source_url, NOW()
    FROM _gs_staging s
    WHERE NOT EXISTS (
        SELECT 1 FROM lead_scraper.oliabo_leads o WHERE o.email = s.email
    )
""")
inserted = cur.rowcount
conn.commit()
cur.execute("DROP TABLE IF EXISTS _gs_staging")
```

This reduced insert time for 3,900 Texas notary leads from ~15 min (row-by-row)
to ~3 seconds (bulk).

## Concurrent-script connection management

When multiple lead-gen scripts run simultaneously, PG connections can exhaust
the pool (max_connections=100, ~65 idle successbrian sessions). Mitigate:

```python
conn = psycopg2.connect(
    host="/var/run/postgresql", dbname="ecosystem_central",
    user="successbrian", connect_timeout=15,
)
```

## Run results (Aug 26, 2026 — 5 datasets)

| Dataset | Raw found | New inserted | Notes |
|---|---|---|---|
| TX Notary (gmd3-bnrd) | 3,902 | 5,807* | 5000 limit, 571K total |
| IL Asbestos (kt5u-9dcu) | 97 | 95 | 151 total |
| OR Notary (m934-wp3t) | 159 | 5 | 178 total |
| NOLA NSTR (2ei9-wqw2) | 1,159 | 0 | pre-existing |
| NOLA STR Apps (en36-xvxg) | 4,336 | 1,516 | some pre-existing |
| **Total** | **7,719 unique** | **7,955** | |

*Two-pass run: 3,502 from first pass + 2,305 from second pass (new only).

## CRITICAL FIX — "server closed the connection unexpectedly" (Aug 27)

The old script opened ONE `psycopg2` connection at the START of `main()` and held
it idle through the entire Socrata fetch. On the full TX-notary drain (571K rows,
~14 min of pure HTTP fetch with zero DB queries), the idle connection was
terminated (idle successbrian sessions are periodically killed for pool hygiene),
so the very first insert statement threw `psycopg2.OperationalError: server closed
the connection unexpectedly … server terminated abnormally`. The 514K fetched
leads were lost (in-memory only) and the run aborted.

**Root cause:** NOT a statement/transaction timeout (all are `0` on this server) —
it is the *idle TCP/backend connection* being reaped while a long fetch runs.

**Fix (now in the script):**
1. Fetch ALL datasets with **no open DB connection** (connect only when inserting).
2. **Checkpoint** fetched leads to `/home/successbrian/scripts/gs_licensing_checkpoint.json`
   BEFORE the insert — a crash no longer loses the fetch; a re-run resumes from the
   checkpoint and skips re-fetching.
3. Open a **fresh connection** for the insert, retry up to 3x.
4. Use `psycopg2.extras.execute_values(..., page_size=5000)` for fast bulk staging
   (514K rows staged in seconds), then a single `INSERT … SELECT … WHERE NOT EXISTS`
   (PG 16 hash anti-join — no index on `email` needed).

**Note on `row_limit`:** the fetch loop always starts at `offset=0`, so it re-reads
rows already drained on every run. That is harmless (dedup absorbs it) but means a
full 571K drain re-fetches ~5K already-inserted notary rows each cycle. Raising
`row_limit` to 600000 is what drained the whole 571K table in one run.

## Run results (Aug 27, 2026 — full TX-notary drain)

| Dataset | Raw valid emails | New unique (in-mem) | Notes |
|---|---|---|---|
| TX Notary (gmd3-bnrd) | 514,375 | 381,925 | `row_limit` 5000→600000 = full 571K drain |
| IL Asbestos (kt5u-9dcu) | 97 | 96 | exhausted (all pre-existing) |
| OR Notary (m934-wp3t) | 159 | 155 | near-exhausted |
| NOLA NSTR (2ei9-wqw2) | 1,159 | 1,157 | near-exhausted |
| NOLA STR Apps (en36-xvxg) | 33,756 | 7,690 | mostly pre-existing from prior drain |
| **Total** | **~549K raw** | **391,023 unique** | **358,258 actually INSERTED** (32,765 already in DB) |

**Largest single-run licensing win to date:** +358,258 new leads in one run.
TX notary (`gmd3-bnrd`) is now FULLY DRAINED — 571,021 records, ~524K with emails
(92% fill), ~382K net-new after dedup. Do not re-run expecting more; it will only
return the already-inserted first ~5K rows. Next expansion must come from NEW
datasets, not this one.
