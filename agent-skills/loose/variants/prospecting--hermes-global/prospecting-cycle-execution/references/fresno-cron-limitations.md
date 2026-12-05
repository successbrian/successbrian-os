## Fresno Cron Limitations (Aug 14, 2026)

When running Fresno prospecting cycles in cron mode, these sources are confirmed blocked:

- SearXNG: returns generic/non-local results (Czech sites, YouTube)
- DuckDuckGo: timeout or "No results found"
- Arbonne/Beachbody/doTERRA: JS-rendered, curl returns empty
- Manta/Yellow Pages/Eventbrite: empty or nav-only HTML
- Instagram API: schema error (`ig_business_category_subvertical deleted`)
- LinkedIn: empty response to curl
- Fresno Chamber: empty response

**Only NPI Registry API + direct psql queries work in cron mode for Fresno.**

## Pipeline Count Discrepancy

`fresno-scout-cycle` skill reports 137,504 total pipeline leads. Direct psql (Aug 14, 2026) returned 133,182. Fresno metro subset is 124,912. Source breakdown: nashville_search=85,384, nashville_search_npi=39,528. Reconciliation needed.

## Source Saturation — `nashville_search` for Fresno Metro (Aug 14, 2026)

The `nashville_search` source tag is **saturated** for Fresno metro territory:
- **96,114 existing leads** already loaded across the 6 target cities
- NPI discovery returned **5,481 dedup hits** against existing fingerprints in a single 102-query cycle
- Only **2 new inserts** attempted; both were cross-city contaminated duplicates from `atlanta_search`
- **Net new prospects:** 0

**Implication:** Do not expect `nashville_search` to yield net-new Fresno metro leads without a new source tag or non-cron enrichment path.

## Fingerprint Dedup Timeout at Scale

Loading all `(first_name, last_name, city)` fingerprints for a saturated source (96K+ rows) via `pg_query()` exceeds the 30s timeout. The query returns a partial set (~13,829 of 96,114), allowing contaminated duplicates to slip through.

**Workaround:** For saturated sources, skip the pre-load fingerprint step and rely on a composite unique index or post-insert dedup job. Alternatively, limit the fingerprint query to recent inserts (`created_date > NOW() - INTERVAL '7 days'`).

## Cross-City Contamination Pattern (Aug 14, 2026)

Two newly inserted `nashville_search` leads were already present with `source='atlanta_search'`:
- Janelle Solis (Tulare) — existed as `atlanta_search`
- Kathryn Colburn (Clovis) — existed as `atlanta_search`

**Detection query:**
```sql
SELECT p.id, p.first_name, p.last_name, p.city, p.source
FROM people.people p
WHERE (LOWER(p.first_name), LOWER(p.last_name), LOWER(p.city)) IN (
    SELECT LOWER(first_name), LOWER(last_name), LOWER(city)
    FROM people.people
    WHERE source = 'nashville_search'
      AND LOWER(state) = 'ca'
)
AND p.source != 'nashville_search';
```

**Mitigation:** After any insert batch, run the duplicate-name query above and mark matches `status='dormant'` rather than deleting (avoids FK lock contention with `people.phones` and `people.pipelines`).

## A2A Hub Status — RECONNECTED (Aug 21, 2026)

The A2A hub at `100.118.196.66:18087` is **reachable from cron mode** — reconfirmed Aug 21, 2026. `message/send` JSON-RPC returns `{"sent": true, "delivery": "queue"}`. **Always use dual-path reporting:** attempt A2A delivery first, then fall back to `agent_reports` INSERT via `memory_writer`. Both paths together provide delivery confirmation.

```python
# Path 1: A2A hub (primary)
payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "message/send",
    "params": {"to": "meghan-alpha", "from": "oliabo-atlanta", "message": report}})
subprocess.run(['curl', '-s', '-X', 'POST', '-H', 'Content-Type: application/json',
    '-d', payload, 'http://100.118.196.66:18087/'], timeout=15)

# Path 2: agent_reports fallback (always)
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'memory_writer', '-d', 'ecosystem_central',
    '-c', f"INSERT INTO lead_scraper.agent_reports ..."], timeout=10, env=env)
```

## Additional Blocked Sources (Aug 22, 2026)

- **Craigslist Fresno** (`fresno.craigslist.org/search/res`): Returns 0 phones, 0 titles, 0 snippets. Page requires session cookies or JS rendering in cron mode.
- **YellowPages** (`yellowpages.com/fresno-ca/...`): Returns Cloudflare challenge page — automated curl access blocked.
- **iBegin directory** (`ibegin.com/directory/...`): Returns HTML but zero extractable names or emails for Fresno wellness businesses.
- **Google Maps** (`google.com/maps/search/...`): JS-rendered — no contact data extractable via curl.
- **Simply Soothing Therapy, Daniel Moultre, The Massage Fresno**: Staff/team/about pages return 404 or empty content. Only business phone numbers available (no individual names).

## Bulk INSERT Timeout Pattern (Aug 22, 2026)

For inserting into `people.people` (200M+ rows):
- `INSERT INTO ... WHERE NOT EXISTS (SELECT 1 FROM people.people WHERE extra_data->>'npi' = ?)` **TIMES OUT** (>15s per row) because JSON extraction requires sequential scan
- `INSERT INTO ... SELECT ... FROM staging WHERE NOT EXISTS` on full table **TIMES OUT** (>180s) when staging has many rows
- **Working pattern:** Pre-verify dedup in Python (load existing NPI names + ALL-source name+city fingerprints into sets), then use plain `INSERT INTO people.people (cols) VALUES (...), (...), (...)` **WITHOUT NOT EXISTS**. 38 rows insert in 1-2 seconds.
- **Alternative:** Write SQL to file with `write_file`, execute with `psql -f file.sql` (avoids subprocess stdin pipe timeout). Use `\copy` for temp table loading if needed within the same file.
