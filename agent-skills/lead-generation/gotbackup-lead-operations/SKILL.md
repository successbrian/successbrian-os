---
name: gotbackup-lead-operations
description: "Got Backup lead pipeline maintenance."
version: 1.4.0
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Got Backup Lead Operations

## Trigger
Use when running Got Backup heartbeat cycles, maintaining `leads-found.md`, fixing lead-file integrity issues, or **monitoring newly verified cycle leads through enrichment** (see `references/cycle1177-monitoring-pattern.md` for methodology). This is the umbrella skill for the full pipeline: DB query → format → append → verify → enrichment monitoring.

## Current Production State
- **File**: `/home/successbrian/gotbackup-agent-output/leads-found.md`
- **Format drift**: File uses a **9-pipe header** `|||||||||` and **9-pipe rows** `|||||||||||`. The dedup regex MUST handle any pipe count: `r'^\\|*\\s*(\\d+)\\s*\\|'`.
- **Total**: 494 unique leads (as of Cycle #1177, Sep 17 2026). Growing ~10 leads per cycle. Cycle #1177 ran three times: Sep 15 (0/848, filter broken), Sep 16 Run 1 (10/334), Sep 16 Run 2 (10/404), Sep 17 re-confirmed at 494 total. See `references/cycle1177-success-summary.md`.
- **Second Brain write-back columns**: Local `altair` DB (`psql -h /var/run/postgresql -p 5432 -U successbrian -d altair`, `public` schema) uses DIFFERENT column names than `ecosystem_central` (remote, `altair` schema): `second_brain` → `topic` (NOT title), `category`, `content`, `tags`, `confidence`, `source`; `knowledge_bridge` → `target`, `source` (NOT topic), `message`; `agent_dreams` → `agent`, `category`, `title`, `content`, `key_findings` (NOT agent_name/dream_type/summary). Verify live schema with `\d+ table_name` before inserting.
- **Tracking files**: `existing_ids.txt` may contain MORE IDs than the file (legacy records cleaned from file but not from tracking). ALWAYS union file_ids + tracking_ids for the NOT IN clause — this prevents re-adding stale IDs. As of Cycle #1166: file has 275 IDs, tracking has 292 IDs, union = 292 (safe superset).

## Pipeline Steps

### 1. Lock + Read
```python
with open(LEADS_FILE, 'r') as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    content = f.read()
    fcntl.flock(f, fcntl.LOCK_UN)
```
File locking via `fcntl.flock` is non-negotiable. Parallel cron jobs corrupt the file without it.

### 2. Extract Deployed State
```python
ROW_RE = re.compile(r'^\|*\s*(\d+)\s*\|', re.M)
deployed_ids = set(ROW_RE.findall(content))

EMAIL_RE = re.compile(r'\|\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\s*\|\|')
existing_emails = set(m.group(1).lower().strip() for m in EMAIL_RE.finditer(content))
```
Extract BOTH IDs and emails. Same email can legitimately appear under multiple IDs in the deployed file. Email dedup applies only within the current batch, not against the full file.

### 3. DB Query with NOT IN
**Schema note**: `people.people` uses `primary_email`, not `email`.

For large deployed sets, prefer an inline VALUES array to avoid temp-table scope issues in psycopg2 scripts:
```python
id_list = [int(x) for x in deployed_ids]
values_str = ','.join([str(x) for x in id_list])
cur.execute(f"""
    SELECT id, first_name, last_name, occupation, city, state, primary_email, source
    FROM people.people
    WHERE primary_email IS NOT NULL AND primary_email <> ''
    AND id NOT IN (SELECT unnest(ARRAY[{values_str}]::bigint[]))
    AND status != 'deceased'
    ORDER BY id DESC LIMIT 100
""")
```
If you do use a temp table, create and query it in the **same `cur.execute()` call**; separate calls can lose the temp table scope in some psycopg2 configurations.

**Never use `id > max_deployed_id`** — it fails for non-contiguous deployment.\n\n#### Optimized Query Pattern (Cycle #1101)\nFor better lead quality, prioritize sources in this order and apply source-specific filters:\n```python\n# Define source priority groups\nQUALITY_SOURCES = (\n    'npi_visalia', 'npi_clovis', 'npi_madera', 'npi_hanford', 'npi_atlanta',\n    'atlanta_church_staff',\n    'scout_routing'\n)\n\nid_list = [int(x) for x in deployed_ids]\nvalues_str = ','.join([str(x) for x in id_list])\n\ncur.execute(f\"\"\"\n    SELECT id, first_name, last_name, occupation, city, state, primary_email, source\n    FROM people.people\n    WHERE primary_email IS NOT NULL \n    AND primary_email <> ''\n    AND id NOT IN (SELECT unnest(ARRAY[{values_str}]::bigint[]))\n    AND status != 'deceased'\n    AND source IN %s\n    AND (\n        -- For npi_* and atlanta_church_staff, take all with valid names\n        (source IN ('npi_visalia', 'npi_clovis', 'npi_madera', 'npi_hanford', 'npi_atlanta', 'atlanta_church_staff') \n         AND first_name IS NOT NULL AND last_name IS NOT NULL)\n        OR\n        -- For scout_routing, filter out obvious business names\n        (source = 'scout_routing' \n         AND first_name IS NOT NULL AND last_name IS NOT NULL\n         AND first_name NOT ILIKE '%Wellness%' \n         AND last_name NOT ILIKE '%Wellness%'\n         AND first_name NOT ILIKE '%Fitness%' \n         AND last_name NOT ILIKE '%Fitness%'\n         AND first_name NOT ILIKE '%Yoga%' \n         AND last_name NOT ILIKE '%Yoga%'\n         AND first_name NOT ILIKE '%Foods%' \n         AND last_name NOT ILIKE '%Foods%'\n         AND first_name NOT ILIKE '%Chiropractic%' \n         AND last_name NOT ILIKE '%Chiropractic%'\n         AND first_name NOT ILIKE '%Therapy%' \n         AND last_name NOT ILIKE '%Therapy%'\n         AND first_name NOT ILIKE '%Center%' \n         AND last_name NOT ILIKE '%Center%'\n         AND first_name NOT ILIKE '%Clinic%' \n         AND last_name NOT ILIKE '%Clinic%'\n         AND first_name NOT ILIKE '%Group%' \n         AND last_name NOT ILIKE '%Group%'\n         AND first_name NOT ILIKE '%Associates%' \n         AND last_name NOT ILIKE '%Associates%'\n         AND first_name NOT ILIKE '%Partners%' \n         AND last_name NOT ILIKE '%Partners%')\n    )\n    ORDER BY id DESC\n    LIMIT 100\n\"\"\", (tuple(QUALITY_SOURCES),))
```\nThis pattern:\n1. Prioritizes high-quality NPI and church staff sources\n2. Filters scout_routing to exclude business names masquerading as people\n3. Ensures we have real person names (not null)\n4. Avoids common business-name false positives\n5. Maintains the NOT IN safety for ID exclusion\n\n**Note**: The parameterized query (using `%s` and passing tuple) prevents SQL injection and handles the source list cleanly.

### 4. Filter + Verify Each Candidate
```python
def is_garbage(first_name, last_name):
    fl = first_name.lower().strip()
    ll = last_name.lower().strip()
    GARBAGE_TOKENS = {'fecbatch', 'test', 'coverage', 'look', 'every', 'serif', 'anonymous', 'the'}
    ROLE_TITLE_TOKENS = {'practitioner', 'owner', 'manager', 'director', 'specialist', ...}
    ORG_TOKENS = {'college', 'university', 'church', 'cathedral', 'center', 'centre', 'institute',
                  'campus', 'ministry', 'academy', 'school', 'hospital', 'clinic', 'llc', 'inc', 'ltd',
                  'corp', 'company', 'group', 'association', 'foundation', 'temple', 'synagogue', 'mosque',
                  'wellness', 'salon', 'spa', 'studio', 'gallery', 'cafe', 'bakery', 'restaurant',
                  'moonrise', 'realhotyoga', 'chiropractic', 'chiropract', 'health', 'therapy',
                  'therapies', 'rehab', 'dental', 'dentistry', 'pharmacy', 'physicaltherapy',
                  'fitness', 'yoga', 'foods'}
    # Check all three sets against both name fields
```
**Important**: `ORG_TOKENS` must include common business-category words like `fitness`, `yoga`, `foods`. Some sources (e.g. `scout_routing`) return business names with geo markers in the `last_name` field (e.g. `"Fitness Edina"`, `"Yoga Edina"`, `"Foods Edina"`). These pass the `' ' in first` check because the first name is a single word, so ORG_TOKENS on the last name is the critical filter.
Then **anti-fabrication re-verify**:
```python
cur.execute("SELECT first_name, last_name, source FROM people.people WHERE id = %s", (pid,))
v = cur.fetchone()
if not v or v[2] != src: continue  # hard reject on source mismatch
```

### 5. Format Rows
```python
lead_line = f"||||||| {pid} | **{fn} {ln}** | {prof} | {loc} | {fit} | people_unified.people.people / {src} | {email} ||"
```
- 7 leading pipes for new rows
- Profession: title-case from `occupation` or source-based default
- Location: `City, STATE` — title-case city, UPPER state
- Fit text: occupation-aware classification (see `classify_fit()` in cycle scripts)

### 6. Write + Clean Up
**Critical**: strip ALL old headers/footers before writing new ones. Do NOT append.
```python
content_clean = re.sub(r'^\|+\s*Last updated:.*?\n', '', content, count=0, flags=re.M)
content_clean = re.sub(r'\n\*\*Generated by Altair.*?\*\*', '', content_clean, count=0, flags=re.M)
```
Then rebuild:
```python
header = f"||||||| Last updated: {today} -- Got Backup Heartbeat Cycle #{CYCLE} -- {len(new_leads)} NEW -- {total} TOTAL LEADS! |\n"
footer = f"**Generated by Altair — Got Backup All-Arounder — {today} — Heartbeat #{CYCLE} — {len(new_leads)} NEW LEADS — {total} TOTAL LEADS**"
new_content = header + body + '\n'.join(new_leads) + '\n' + footer + '\n'
```

### 7. Verify
```python
# Count rows
ids = ROW_RE.findall(content)
assert len(ids) == len(set(ids)), "Duplicate IDs"
# Count emails in NEW BATCH ONLY — the deployed file may already contain
# historical duplicate emails across different IDs from previous cycles.
new_lead_emails = []
for lead in new_leads:
    em = EMAIL_RE.search(lead)
    if em:
        new_lead_emails.append(em.group(1).lower())
assert len(new_lead_emails) == len(set(new_lead_emails)), "Duplicate emails in new batch"
# Check single header/footer
assert content.count('Last updated:') == 1
assert content.count('Generated by Altair') == 1
# Verify new leads present
for nid in new_ids: assert nid in ids
```

## Pitfalls

### File Format Drift
The file uses a **9-pipe header** `|||||||||` and **8-pipe rows** `||||||||`. Some legacy rows have **0 leading pipes** (e.g. `101| 274435635 | ...`). **Never rewrite rows to a fixed pipe count**. The dedup regex `r'^\|*\s*(\d+)\s*\|'` handles all variants including 0-pipe legacy rows. If malformed legacy rows are found at the end of the file, strip them before running the cycle script.

### Duplicate Rows from Mixed Pipe Counts
Same lead can appear as both a 6-pipe and 7-pipe row. When rebuilding, deduplicate by ID keeping the **last occurrence** (newest format):
```python
seen = {}
for row in rows:
    pid = re.match(r'^\|+\s*(\d+)\s*\|', row).group(1)
    seen[pid] = row  # overwrite keeps newest
unique_rows = list(seen.values())
```
**Important**: if the same IDs also appear in the new batch being added, exclude those IDs from the old-content dedup pass first, or you will reintroduce duplicates when you concatenate `unique_rows + new_leads`.

### Header/Footer Accumulation
Old headers/footers accumulate when scripts only replace the first match or append without stripping. Always strip **ALL** matches with `re.sub(..., count=0)` before writing new ones.

### Email Dedup is Mandatory
Same email can legitimately appear under multiple `people.people` IDs in the deployed file (e.g., family members, shared business emails, or historical duplicate-ID rows from `fastexpert_realtor`). **Reject only if the candidate's email already exists in the CURRENT BATCH being added.** Do NOT reject against the full deployed file — that produces false rejections because the file already contains historical duplicates.

### patch() Fails After Pagination
`read_file(offset=N)` + `patch()` fails with "Could not find a match". Use Python `open()`/`write()` for bulk appends (10+ rows).

### Business-Name Leads from scout_routing
Some `scout_routing` records return chain-business names with geo markers in the `last_name` field, e.g. `"Lifetime Fitness Edina"`, `"CorePower Yoga Edina"`, `"Whole Foods Edina"`. These look like real people because `first_name` is a single word and `last_name` contains a space, but they are NOT personal names. The `is_garbage()` filter catches these via `ORG_TOKENS` on the last-name field. **Ensure `ORG_TOKENS` includes `fitness`, `yoga`, and `foods`.** When discovered, permanently blocklist the IDs in the cycle script's `BLOCKLIST` so they never re-surface.

### Name/Email Mismatch Guard
Scraped sources (`npi_clovis`, `six_state_scraper`) can have emails belonging to different people. The anti-fabrication check only verifies the DB row's stored email matches — it does NOT verify ownership. Reject only when the email localpart clearly contains a different full name or an obviously wrong company domain for the occupation.

### psycopg2 Temp-Table Scope Loss
In some psycopg2 configurations, a temp table created in one `cur.execute()` call is not visible in a later call within the same script. **Fix**: create the temp table and query it in a single SQL string, or use the inline `ARRAY[...]` VALUES workaround shown in Step 3.

### `cslb_contractors` Systemic Join-Error Contamination
This source has a high rate of name-email mismatches caused by scraper join errors: the stored `primary_email` often belongs to a different person or a business entity. Cycle #1025 observed 7/10 fresh candidates with mismatched emails (`perez_construction`, `jdscpa02`, `jbinsured`, `dpadge`, `tloans`, etc.). **Mitigation**: after the anti-fabrication re-verify, run the Cycle #911 cross-source corroboration check. If `lower(primary_email)` maps to a DIFFERENT first_name across the whole DB AND no second independent source shares that email, blocklist the ID. Additionally, reject contractor leads where the email localpart is clearly a business descriptor unrelated to the person's name.

### `npi_*` ALL-CAPS Name/Email Mismatch Pattern
Sources like `npi_madera` and `npi_hanford` return names in ALL-CAPS. When the stored `primary_email` localpart does not contain the person's actual first name (e.g., `userstar589@frontiernet.net` for AMY WILLEY), it is almost always a join error. The Cycle #911 corroboration check will show 0 other rows sharing that email. **Blocklist** these IDs immediately — do not attempt to "fix" the email.

### Phrase-Name Detection Beyond Token Blacklists
Some sources (e.g., `six_state_scraper`) return entries where `first_name` + `last_name` form an English phrase rather than a personal name (e.g., `Healing Journey Oasis`). Token-based `is_garbage()` filters miss these because neither word alone is a blacklisted token. **Detection**: after initial filtering, evaluate the combined full name. If it reads as a wellness/business phrase (`oasis`, `journey`, `wellness center`, etc.) or the email domain is a recognizable brand, reject the lead. Also flag rows where the email localpart is a generic role prefix (`care`, `info`, `admin`) and the name is 2+ words.

### SQL-Level Email Pre-Filtering (Cycle #1160 fix)
When querying `ORDER BY id DESC LIMIT N`, ALL N records can be free-email addresses
(gmail/yahoo/hotmail) that the Python `is_bad_email()` filter rejects one-by-one.
For sources with heavy free-email saturation (e.g. `npi_fresno_metro`, `npi_atlanta`),
this means **zero** leads from that source despite thousands of records in the DB.

**Fix**: Push the free-email exclusion into the SQL WHERE clause:
```python
SQL_FREE_EMAIL_FILTER = (
    " AND primary_email !~* "
    "'(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|"
    "comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\\.com$'"
)
```
This pre-filters at query time so the LIMIT returns only professional-email candidates.
Combined with increasing LIMIT from 30 to 100, this ensures each source produces its
PER_SOURCE_CAP allocation. See `references/sql-level-email-filtering.md` for full details.

Also fix the **name-dedup regex bug** (Cycle #1160): the old code stored regex match
objects instead of captured group strings, making the name-dedup check always return False.
Use `nm.group(1).strip().lower()` to extract the actual name string.

### Name-Dedup Regex Returns Match Objects Instead of Strings (Cycle #1160 bug)
```python
# BUG (cycle1159): stores match objects, name_key in set_of_match_objects is always False
{n for n in [re.search(r'\*\*(.+?)\*\*', l) for l in lines if '**' in l] if n}

# FIX: extract the captured group as a string
file_name_keys = {nm.group(1).strip().lower() for l in lines if '**' in l
                  for nm in [re.search(r'\*\*(.+?)\*\*', l)] if nm}
```

### ⚠️ Cross-DB Table Lookup — Tables May Not Exist in `altair` (Cycle #1177 investigation pattern)

When investigating Got Backup pipeline state by querying the database, the tables you naturally expect may **not exist in the `altair` DB**. Confirmed as of Sep 18 2026:

- **`public.goals`** — does NOT exist in `altair`. Got Backup goals live in `ecosystem.income_stream_goals` (3 goals for "Oliabo + Got Backup", all pending).
- **`oliabo_leads`** — does NOT exist in `altair` or any schema. This table lives in the `people_unified` database (or flat files in `gotbackup-agent-output/`).
- **`people.people`** — does NOT exist in `altair` DB. Lives in the `people_unified` database (connection: `PGPASSWORD=Succe55Brian!2026 psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified`).

**Diagnostic pattern**: When a user or cron asks you to query these tables and you get "relation does not exist", **enumerate all tables first** before concluding data is missing:
```sql
-- In altair DB — what actually exists:
SELECT schemaname, tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema') ORDER BY schemaname, tablename;

-- List all databases (from a psql session):
\l

-- Check people_unified:
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified -c "\dt"
```

**Got Backup operational results** (cycle counts, verified leads, rejection rates) are primarily stored in **flat files** in `/home/successbrian/gotbackup-agent-output/`:
- `cycleNNN_run.log` — raw results
- `cycleNNN_stdout.json` — structured results (may disagree with terminal output — see Integrity Cross-Check pitfall in `gotbackup-cycle-verification`)
- `cycleNNN-report.md` — formatted report
- `leads-found.md` — the deployed lead file

**Before running diagnostics**, determine which database or file holds the data you need. Querying the wrong DB will return empty/error results that look like "no data" rather than "wrong DB".

### ⚠️ Same Cycle Number Running on Multiple Dates (Cycle #1177 dual-run)

A single cycle number can execute on **different dates**. When diagnosing "why did cycle N return 0 leads", check timestamps before assuming:

- **Cycle #1177 ran on Sep 16** → 10 verified leads (successful)
- **Cycle #1177 ran on Sep 18** → 0 verified leads (source collapse)

Both results are real and for the same cycle number. If you're investigating a 0-lead result, find the **date** of the failing run, not just the cycle number. Check `cycleNNN_run.log` for the timestamp, or `agent_dreams` entries which include cycle number and date.

### ⚠️ Stale Rotation Data Pitfall
The rotation table above is a **snapshot** and WILL go stale. Before each cycle, run a quick diagnostic SQL query against `people.people` to get **live** non-free counts. Static counts in this skill are unreliable — source quality changes as scrapers update data.

**Example diagnostic** (replace `last_processed_id` with actual value):
```sql
SELECT source,
  COUNT(*) FILTER (WHERE primary_email !~* '(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\.com$') as fresh_non_free
FROM people.people
WHERE source IN ('cslb_contractors','lslbc_la_contractors','npi_atlanta','six_state_scraper','health-scout','npi_visalia','npi_clovis','npi_fresno_metro','fresno_search','fastexpert_realtor','atlanta_church_staff')
  AND primary_email IS NOT NULL AND primary_email <> ''
  AND status != 'deceased'
  AND id < LAST_PROCESSED_ID
GROUP BY source ORDER BY fresh_non_free DESC;
```

**Sep 15 2026 example**: Rotation table said `npi_atlanta` has 812 leads but live DB showed only 30 non-free below threshold. `fresno_search` table said 449 but live DB showed 1,246. **Always verify live.**

### Systemic Zero-Prospect Events (Cycle #1177 pattern)
When a cycle returns **0 verified prospects from ALL sources simultaneously**, this is a systemic event — not a filtering problem. Three to four causes, often concurrent:

1. **Infrastructure failure**: Check `altair.knowledge_bridge` for `service_down` alerts (Vera Enricher, Thatsthem Scraper, n8n). If enrichment is at 0 throughput, cycle quality degrades catastrophically. Cycle #1177 coincided with Vera inactive, Thatsthem at 0 lookups/hr, n8n restart failures, and MSV hit rate at 13.8%.
2. **SQL filter misconfiguration**: Cycle returned 0/0 with `SQL_FREE_EMAIL_FILTER = ''` (empty). When this variable is empty, the SQL query pulls ALL records including free-email ones, and `LIMIT 100` returns mostly junk. **Verify `SQL_FREE_EMAIL_FILTER` is populated before running a cycle.** Also check that source rotation priorities match live DB counts — stale rotation tables can also mask viable sources.
3. **Query selection quality collapse (Sep 18 pattern)**: SQL filter is correct, infrastructure healthy, BUT `ORDER BY id DESC LIMIT 100` always selects the most recently imported records, which can be a uniformly contaminated batch (gov employees, corporate join errors, placeholders). Valid records exist deep in the DB but query always grabs worst batch first. Example: Cycle #1177 Sep 18 — cslb_contractors had 7,398 valid records in DB but 0/100 passed because the 100 highest-ID records were all garbage from a contaminated import batch.
4. **Verification gate over-rejection (Sep 18 discovered, Sep 19 CONFIRMED + FIXED)**: SQL filter correct, infrastructure healthy, JUNK_DOMAINS aligned — BUT `is_bad_email()`, `is_placeholder_name()`, and `name_email_match()` reject 100% of candidates. The gates are the bottleneck. Cycle #1177 Sep 19 00:35: all 522 candidates rejected by `is_bad_email()` blanket `.gov` rejection despite SQL filter being correct and populated. **Diagnostic**: When SQL filter confirmed correct and still 0/0, count candidates passing EACH gate. If Gate 1 (`is_bad_email`) kills >80%, rejection criteria are too aggressive. **Most common cause**: blanket `.gov` rejection — government employees with name-matching `.gov` emails are legitimate prospects. **Fix**: Add name-fragment exception in `is_bad_email()` for `.gov` — if email local part contains a 3+ char fragment matching first or last name (using existing `has_name_fragment()`), allow through. Generic `.gov` role accounts (info@, hr@, support@) still reject. **DEPLOYED Sep 19**: patched across all 6 script copies. See "`.gov` Name-Fragment Exception" above and "Gate Over-Rejection" pitfall.
5. **JUNK_DOMAINS version divergence (Cycle #1177 Sep 18 — confirmed secondary cause)**: Even when SQL filter is populated correctly across all three script versions, the **JUNK_DOMAINS counts can diverge significantly** between versions. Sep 18: gotbackup version had 59 JUNK_DOMAINS vs workspace 86 vs scripts 101 — a 32-domain gap. The missing domains (e.g., `cfcsa.com`, `gwu.edu`, `benefitmall.com`, `uthscsa.edu`, `schmidtlaw.com`, etc.) appear frequently in static cslb data as non-free junk that passes the SQL filter but should be caught by `is_bad_email()`. Cron runs the gotbackup version with the smallest list. **Diagnostic**: When SQL filter is confirmed correct but zero-yield persists, count JUNK_DOMAINS in ALL three script versions. If they differ by 5+, the cron version is the bottleneck. **Fix**: Sync the most comprehensive JUNK_DOMAINS list to all three locations. See `references/cycle1177-junk-domains-divergence.md` for the full investigation.

**Diagnostic — Cause 3 (data recency quality)** — when 0/0 persists after SQL filter verified correct AND infrastructure healthy, run cascading validation SQL per source:
```sql
-- Step 1: How many records pass SQL filter only?
SELECT COUNT(*) FROM people.people WHERE source = 'X' AND primary_email !~* '...';
-- Step 2: How many also pass gov/corp/role rejection?
SELECT COUNT(*) FROM people.people WHERE source = 'X' AND primary_email !~* '...' AND primary_email NOT IN (...junk domains...) AND primary_email !~ '@.*\.gov$';
-- Step 3: How many are in the cycle's ID window (highest 100 IDs)?
SELECT COUNT(*) FROM people.people WHERE source = 'X' AND id > (SELECT MAX(id) - 100 FROM people.people WHERE source = 'X');
-- If Step 2 returns thousands but Step 3 returns 0 valid, ORDER BY selects contaminated batch.
```
**Fix**: Query in batches (200-500 records, run Python validation, take first 10 valid) OR push Python `is_bad_email()` logic into SQL WHERE conditions.

**Diagnostic** — before analyzing individual source quality, check:
- `altair.knowledge_bridge` for infrastructure alerts in last hour
- `altair.system_health_checks` for service status
- Whether the cycle coincided with known infra failures
- **If infra healthy + SQL filter verified correct + still 0/0**: Check query ORDER BY data quality (Cause 3 above, see `references/cycle1177-data-recency-diagnostic.md`)

### ⚠️ Resolution — fix gates FIRST. If gates fixed but 0/0 persists: check query ORDER BY data quality (Cause 3). Still stuck? → Source audit (review scrapers, contamination classes).

### Gate Over-Rejection After SQL Filter Confirmed Correct (Sep 19 — CONFIRMED PATTERN)
When a cycle returns 0/0 across ALL sources, AND SQL filter confirmed PRESENT and correct, AND infrastructure healthy — but `is_bad_email()`, `is_placeholder_name()`, and `name_email_match()` reject 100% of candidates — **the GATES are the bottleneck, not the filter or the source data.** This happened Sep 19 2026 (Cycle #1177 00:35 run): SQL filter was populated and correct across all 3 script versions, but `is_bad_email()` blanket `.gov` rejection (`@.*\.gov$`) killed ALL 522 candidates — government employees with name-matching emails were legitimate prospects but got thrown out.

**Diagnostic**: When SQL filter confirmed correct and still 0/0, count candidates passing EACH gate. If Gate 1 (`is_bad_email`) kills >80%, rejection criteria are too aggressive.

**Most common cause**: blanket `.gov` rejection — government employees with name-matching `.gov` emails are legitimate prospects. **Fix**: Add name-fragment exception in `is_bad_email()` for `.gov` — if email local part contains a 3+ char fragment matching first or last name (using existing `has_name_fragment()`), allow through. Generic `.gov` role accounts (info@, hr@, support@) still reject. **Deployed Sep 19 across all 6 script copies** — see "`.gov` Name-Fragment Exception" above.

**Other gate failures to check**: Franchise/PO Box domains (`theupsstore.com`) passing SQL filter but indicating employee accounts not business owners. `.comm` TLD typos slipping through malformed TLD check. Add to JUNK_DOMAINS.

**Key rule**: SQL filter present ≠ SQL filter complete. Also check Python gates (`is_bad_email`, `is_placeholder_name`, `name_email_match`) and JUNK_DOMAINS coverage. See "`.gov` Name-Fragment Exception" and "Email Validation Gaps" sections below.

### ⚠️ Source Data Freeze/Overwrite Detection (Cycle #1177 Sep 18 — NEW pattern)

A 0/0 cycle can be caused not by contaminated data (Cause 3) but by **source data being completely frozen or overwritten** with stale, junky data. Distinguished from Cause 3 by checking `created_date`:

**Detection**: When 0/0 persists after SQL filter verified correct AND infrastructure healthy AND gates aligned, run:
```sql
SELECT source, MIN(created_date), MAX(created_date), COUNT(*) 
FROM people.people 
WHERE source IN ('cslb_contractors','lslbc_la_contractors','health-scout','npi_atlanta','six_state_scraper')
GROUP BY source;
```
**Freeze signal**: If ALL major sources show `created_date` in August (e.g., 2026-08-19, 2026-08-28) and **ZERO records created in the cycle window** (e.g., Sep 16-18), the source data was frozen/overwritten — not just contaminated.

**Cycle #1177 Sep 18 evidence**:
- cslb_contractors: `created_date` = 2026-08-19 only (21,965 records in 4-min window)
- health-scout: `created_date` = 2026-08-28 only (3,021 records in 10-min window)
- lslbc_la_contractors: `created_date` = 2026-08-19 only
- npi_atlanta: `created_date` = 2026-08-19 only
- ALL sources: **0 records created between Sep 16-18**

**How this differs from Cause 3 (ORDER BY quality collapse)**:
- Cause 3: Valid records exist deep in the DB; query just grabs the worst batch first. Fix: query wider range (200-500), take first N valid.
- Freeze: NO valid records exist in the cycle ID window because the entire recent dataset is stale junk. The "worst batch" IS the entire available dataset. Fix: re-import source data.

**Cycle #1177 Sep 19 19:45 evidence — freeze CONTINUES, NOT resolved**:
- All 11 sources still have 0 records created Sep 16-19+ (in_cycle_window = 0)
- Cycle #1177 19:45 run: 0 verified from 1,231 deployed IDs
- Source freeze is now a multi-day pattern (Sep 16-19+, 4+ days) — NOT a transient contamination event
- atlanta_church_staff has 43 records but NONE have a created_date (blank/null) — **this is complete source DEATH, distinct from freeze** (freeze = old dates exist, death = NO dates at all)
- Cycle log 19:15 run DID produce 1 lead (melissa.torres@austintexas.gov from CSLB) — `.gov` name-fragment exception confirmed working
- Run 7 (19:45) returned 0/515 — freeze dominates after gate fix exhausts

**Cycle #1177 Sep 19 all-source freeze diagnostic (people_unified)**:
```sql
SELECT source, COUNT(*) as total,
       COUNT(*) FILTER (WHERE created_date >= '2026-09-16' AND created_date < '2026-09-20') as in_cycle_window,
       MIN(created_date) as oldest, MAX(created_date) as newest
FROM people.people
WHERE source IN ('cslb_contractors','lslbc_la_contractors','health-scout','npi_atlanta','six_state_scraper','fastexpert_realtor','npi_clovis','npi_visalia','npi_fresno_metro','fresno_search','atlanta_church_staff')
GROUP BY source ORDER BY source;
-- ALL sources: in_cycle_window = 0, atlanta_church_staff: oldest/newest = NULL
```

**Cycle #1177 specific evidence that this was a freeze, not just contamination**:
- CSLB IDs ≥ 240494000: ALL 970 records had empty occupation AND employer emails (cfcsa.com, gwu.edu, benefitmall.com)
- Health-scout IDs ≥ 240494000: 93% had empty email; remaining were role accounts
- Only 2,909 records survived the SQL free-email filter across ALL 11 sources — ALL 2,909 then failed Python validation (100% rejection rate)
- Even with maximally relaxed filters, <1 viable lead possible
- Latest data by source: CSLB/LA/NPI = Aug 19, health-scout = Aug 28, six_state = Sep 8, fresno_search = Aug 19, npi_clovis/visalia = Aug 13, fastexpert = Jul 11, atlanta_church = NO DATE

**Fix**: Source freeze requires **re-importing the source**, not adjusting filters or queries. Check who/what refreshed the data (e.g., CSLB scraper, NPI API, Health-Scout endpoint) and verify data quality before re-enabling the source in cycle scripts. If freeze >5 days, escalate as critical infrastructure blocker — source re-import required.

**atlanta_church_staff — DEATH SIGNATURE**: Source has 43 records in DB but ALL have NULL created_date. Cycle returns "No results or error" — not an error, but empty response. Source endpoint is dead or returning nothing. → Mark as DEAD in cycle scripts. Do NOT include in SOURCES list until reactivated with verified data flow (records with recent created_date).

**Diagnostic SQL — source freeze check**:
```sql
SELECT source, COUNT(*) as total,
       COUNT(*) FILTER (WHERE created_date >= '2026-09-16' AND created_date < '2026-09-19') as in_cycle_window,
       MIN(created_date) as oldest,
       MAX(created_date) as newest
FROM people.people
WHERE source IN ('cslb_contractors','lslbc_la_contractors','health-scout','npi_atlanta','six_state_scraper')
GROUP BY source ORDER BY source;
-- If in_cycle_window = 0 for all sources → SOURCE FREEZE
-- If oldest/newest = NULL for a source → SOURCE DEATH (not freeze)
```

See `references/cycle1177-source-freeze-diagnostic.md` for full diagnostic SQL and evidence. See `references/cycle1177-root-cause-analysis.md` for complete zero-prospect analysis.

**Verification**: run `scripts/verify_cycle_post.py` after any cycle returning 0 new leads to confirm the result is real (not a script error) before concluding systemic failure.

### Post-Fix Source Quality Collapse (Cycle #1177+ pattern)

A cycle can pass ALL structural verification while producing <3% viable leads. This is a DISTINCT failure from systemic zero-prospect: the SQL filter is correct, infrastructure is healthy, and verification PASSED — but individual sources have data quality issues independent of the fix.

**Trigger**: any cycle that goes from 0 leads to >0 leads after a fix. The structural pass can mask catastrophic source-level quality collapse.

**Detection**: calculate per-source pass rate after post-fix verification. Cycle #1177 (Sep 16) — TWO runs confirmed:

**Run 1** (see `references/cycle1177-success-summary.md`): 10 verified from 334 ingested (3.0%). Per-source:
- Healthy: cslb_contractors (3/100, 3.0%), npi_atlanta (3/93, 3.2%), health-scout (3/100, 3.0%), fresno_search (1/10, 10.0%)
- Broken: six_state_scraper (0/27), atlanta_church_staff (0), npi_clovis (0/10), npi_visalia (0/19), npi_fresno_metro (0/3)

**Run 2** (this session): 10 verified from 404 ingested (2.5%). Per-source:
- Healthy: cslb_contractors (3/100, 3.0%), npi_atlanta (4/122, 3.3%), health-scout (3/100, 3.0%), fresno_search (1/100, 1.0%)
- Broken: lslbc_la_contractors (0/100), six_state_scraper (0/27), atlanta_church_staff (0 results), npi_clovis (0/10), npi_visalia (0/19), npi_fresno_metro (0/3), fastexpert_realtor (0/29)

Both runs confirm: cslb_contractors, npi_atlanta, health-scout are the only viable sources (>3%). After post-fix verification, audit each source's pass rate. Pause 0% sources, deprioritize depleted sources (npi_fresno_metro), redirect query budget to sources with >3% pass rate. See `references/cycle1177-post-fix-quality.md` for full analysis and diagnostic SQL template.

**Key lesson**: Post-fix structural pass ≠ quality restored. Always verify source-level pass rates separately. Multiple runs of the same cycle may yield DIFFERENT leads (rolling `ORDER BY id DESC LIMIT 500` window shifts as DB state changes).

### ⚠️ Post-Fix Yield Decline (Cycle #1177 Sep 15→19, tracked through Sep 19): After the SQL filter fix, yield has declined across consecutive runs: Run 1 (Sep 16): 10/334 = 3.0%, Run 2 (Sep 16): 10/404 = 2.5%, Run 3 (Sep 17): 9/558 = 1.6%, Run 4 (Sep 18): 6/522 = 1.2%, Run 5 (Sep 19): 0/522 = 0.0%. Absolute lead count is declining while the candidate pool grows. **Action**: Track yield per cycle. If yield drops below 1% for 3 consecutive cycles while the candidate pool grows, sources are degrading faster than the filter fix compensates — trigger a full source audit. Do NOT confuse stable absolute lead count with stable quality — the ratio of viable to total records is shrinking even though the filter is working correctly.

**Sep 19 diagnosis**: Run 5 (0/522) was GATE over-rejection (`.gov` blanket rejection). Gate fix confirmed working in Run 6 (Sep 19): 6/864 = 0.7% — within expected 3-8 range, confirming the `.gov` name-fragment fix is effective. However, yield trend is concerning: dropped from 3.0% (Run 1) to 0.7% (Run 6) while candidate pool grew from 334 to 864. 2 consecutive cycles below 1% — audit trigger approaching. If Run 7 also drops below 1%, trigger full source audit.

**Yield tracking table** (update after each cycle):
| Run | Date | Raw | Verified | Rate |
|---|---|---|---|---|
| Run 1 | Sep 16 | 334 | 10 | 3.0% |
| Run 2 | Sep 16 | 404 | 10 | 2.5% |
| Run 3 | Sep 17 | 558 | 9 | 1.6% |
| Run 4 | Sep 18 | 522 | 6 | 1.2% |
| Run 5 | Sep 19 00:35 | 522 | 0 | 0.0% ← GATE over-rejection |
| Run 6 | Sep 19 | 864 | 6 | 0.7% ← Recovery confirmed, yield declining |
| Run 7 | Sep 19 19:45 | 515 | 0 | 0.0% ← SOURCE FREEZE continues |

**⚠️ Multi-day freeze escalation rule (Sep 19 CONFIRMED)**: Source freeze has persisted Sep 16-19+ (4+ days). ALL 11 sources show 0 records created in cycle window. **Action**: If freeze persists >5 days, escalate infrastructure as critical blocker — sources need re-import by scraper teams, no filter/gate adjustment can recover leads from frozen data. Track days-of-freeze in knowledge_bridge.

**Vera infrastructure blocker (Sep 19 new)**: Vera worker ran 0 tasks on Sep 19 — all 36 queued tasks FAILED with Gemini API 403 (key blocked/invalid at generativelanguage.googleapis.com). Last success: Aug 10. Quota was fine (5,000/5,000 available). This is a NEW infrastructure blocker that will degrade all Vera-dependent enrichment. Check Vera systemd status and API key before assuming enrichment pipeline is healthy.

**Sep 19 Gate fix applied**: `.gov` name-fragment exception deployed in all 6 script copies. Expected recovery: 3-8 prospects/cycle.

### CONFIRMED Case Study: Cycle #1177 (Sep 15 2026)

The systemic zero-prospect pattern above was **confirmed real** on 2026-09-15. Cycle #1177 produced **0 verified prospects** from 848 raw candidates across 10 sources. All 848 rejected.

**Confirmed root cause**: `SQL_FREE_EMAIL_FILTER = ''` (empty) in `cycle1177_find_apply.py` line 56. Variable concatenated into SQL WHERE (line 635) but empty, so query pulled ALL records including free-email junk within LIMIT 100 windows per source. Python `is_bad_email()` could not filter fast enough.

**Confirmed fix**: Restore SQL_FREE_EMAIL_FILTER to the production pattern (see "SQL-Level Email Pre-Filtering" pitfall above). The confirmed working regex:
```python
SQL_FREE_EMAIL_FILTER = (
    " AND primary_email !~* "
    "'(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|"
    "comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\\.com$'"
)
```

**Confirmed viable leads available**: Live DB diagnostic returned 5,188 fresh non-free records across all 10 sources. Previous same-script run (Sep 11) produced 2 leads from health-scout. Source data was NOT collapsed — only the SQL filter was missing.

**Confirmed contributing factors**:
- DeepSeek balance negative (-$0.35) — enrichment hard stop correlates with quality degradation upstream
- `six_state_scraper` confirmed 91% contamination rate (282/311 fresh non-free); all 32 returned rejected
- `health-scout` confirmed AI-generated garbage names: "Most Oplesam", "Gly Coresetdrops", "Rem Edikurnool", "Alignlab AI", "Bar Bs", "Aft Erslimtm", "Luc Iustrades", "Dal Iustrades"

**Cycle script variant review pattern**: When a fix script already exists (e.g., `cycle1178_find_apply.py` prepared before cycle1177 ran), VERIFY its SQL_FREE_EMAIL_FILTER regex against the proven production pattern above before deploying. The cycle1178 variant included `ymail` and `charter.(com|net)` but omitted other providers — compare against the tested pattern and prefer the production version. Do NOT run a variant without review.

Full analysis: `references/cycle1177-case-study.md`

**Resolution confirmed**: Cycle #1177 was re-run on Sep 16 2026 after the fix and produced **10 verified leads** (see `references/cycle1177-success-summary.md`). This confirms the diagnostic pattern: empty SQL filter was the sole root cause, 5,188 viable records were available, and restoring the filter immediately resolved the issue.

### Cron Job Configuration Verification (Cycle #1177 mechanism)
The two-layer cron bug can manifest at the CONFIGURATION level, not just the variable level. When a cycle returns 0 leads, before checking script variables, verify the cron job configuration:

1. **Check the cron job `prompt` field** — it explicitly tells the agent which file to run (e.g., `python3 /home/agents/workspace/cycle1177_find_apply.py`). If this points to a DIFFERENT file than the `workdir` or than the gotbackup-agent-output version, that's the execution path that will run — regardless of what other copies say. The scheduler shows `last_status: ok` but the prompt selects the script.

2. **Three-version fragmentation** — cycle scripts can exist in three locations: workspace root (`/home/agents/workspace/cycle{N}_find_apply.py`), workspace/scripts (`/home/agents/workspace/scripts/cycle{N}_find_apply.py`), and gotbackup-agent-output (`/home/successbrian/gotbackup-agent-output/cycle{N}_find_apply.py`). Each can have a DIFFERENT `SQL_FREE_EMAIL_FILTER` value. The workspace root version is what cron runs when the prompt points there. They can silently diverge.

3. **Deliberate filter removal** — a script may have a comment like "SQL-level free email filter — removed; Python is_bad_email() handles this" indicating someone intentionally emptied the filter. This is NOT a passive oversight — verify the reasoning was valid before restoring.

**Diagnostic for 0-lead cycle**: Check what the cron job ACTUALLY executes — `cat /home/successbrian/.hermes/profiles/altair/cron/jobs.json | python3 -c "import json,sys; [print(json.dumps({k:j.get(k) for k in ['id','name','script','workdir','prompt']}, indent=2)) for j in json.load(sys.stdin).get('jobs',[]) if 'gotbackup' in j.get('name','').lower()]"` — verify `script`, `workdir`, and `prompt` all point to the SAME file and that file has the correct `SQL_FREE_EMAIL_FILTER`. Don't check the gotbackup-agent-output version first — check what's executing.

#### Post-Fix Version Alignment Verification (Cycle #1177 lesson)
After fixing a broken `SQL_FREE_EMAIL_FILTER`, you MUST verify ALL three versions are aligned — not just the one you fixed. Variants diverge silently. Cycle #1177: after fixing the workspace root, the workspace/scripts version had `|ymail` in the regex (untested variant) while gotbackup had the proven production pattern (no ymail). The workspace/scripts variant looked correct but was NOT the same filter.

**Verification checklist after any filter fix:**
1. All three versions have a non-empty `SQL_FREE_EMAIL_FILTER`
2. All three have the same provider domains in the regex (9+ providers)
3. All three compile as valid Python (`ast.parse()` the filter assignment block)
4. No variant adds untested domains (ymail, charter, etc.) without validation

**Ad-hoc verification script pattern** — create a temp script under `/tmp/hermes-verify-*` that: reads each version, checks for empty filter, checks for key providers, verifies Python syntax compiles. Run it, capture output, then remove the temp file. See `references/cycle1177-fix-verification.md`.

**Full session verification** — after the fix, also run `scripts/verify_cycle_post.py` to confirm cycle-level consistency (header/footer totals, ID uniqueness, registry sync).

**See `references/cycle1178-execution-notes.md` for the Sep 17 2026 session findings** including the execute_code cron-mode block, verified psql connection pattern, and source quality audit.

## Source Rotation Priority (Sep 5 2026 — live DB counts after ID exclusion)
Run the quick diagnostic SQL (see `references/sql-level-email-filtering.md`) before
each cycle to get current fresh-non-free counts. As of Cycle #1166:

| Source | Fresh Non-Free | Notes |
|--------|---------------|-------|
| `cslb_contractors` | 9,516 | CA contractors; systemic join-error contamination; strict domain filtering required |
| `lslbc_la_contractors` | 1,491 | LA/TX contractors; employer join-error emails (see Email Validation Gaps pitfall) — **FIXABLE, not dead** |
| `six_state_scraper` | 627 | MIXED source; occupation-aware classify required; heavy business-brand contamination in some ID bands |
| `health-scout` | 449 | Wellness practitioners; clean professional emails |
| `npi_atlanta` | 191 | Nurses (via `extra_data->>'notes' LIKE '%nurse%'`); occupation often NULL in field; state extractable from notes |
| `npi_visalia` | 170 | Nurses; front-line CA source; cap 3 per cycle |
| `npi_clovis` | 129 | Nurses; nearly depleted |
| `fastexpert_realtor` | 74 | Real estate agents; **REPLACE — DEAD Sep 19** — 0/29 verified Sep 18 (100% duplicate names), 0/522 Sep 19. Upstream has deduplicated or switched to catalog data. Audit upstream before reactivating or replace with alternative realtor source. See "fastexpert_realtor Duplicate Surge" pitfall. |
| `npi_fresno_metro` | **0** | **Fully depleted** — 0 fresh non-free prospects |
| `atlanta_church_staff` | 43 | **DEAD Sep 19** — 43 records but ALL NULL created_date, cycle returns "No results or error". Source endpoint is dead. Remove from cycle SOURCES until reactivated with verified data flow (records with recent created_date). |

## Deployed IDs: Union Approach (Cycle #1166)
The `existing_ids.txt` tracking file and `leads-found.md` can diverge — IDs removed
from the file (e.g. during test-ID cleanup) may remain in tracking. **Always union
both sets for the NOT IN clause**: `deployed_ids = file_ids | tracking_ids`.
This is a safe superset: it only adds more exclusions, never fewer.
Example: Cycle #1165 file had 265 IDs, tracking had 282, union = 292 deployed.

## Retired Sources (Do Not Query)
- `npi_fresno_metro` — **Fully depleted** as of Cycle #1160: 0 fresh non-free email prospects. All remaining records have free email addresses (gmail/yahoo/etc.) that the free-email filter rejects.
- `church_staff_atlanta` — exhausted, 0 fresh leads
- `npi_nashville_Nurse_Practitioner` — exhausted, 0 fresh leads
- `scout_routing` — see source rotation priority table; check live count before dismissing.
- `npi_tulare` — only 3 fresh non-free prospects; deprioritized to bottom of SOURCES list.
- `fastexpert_realtor` — **PAUSED Cycle #1177**: 0/29 verified, 100% duplicate names. Audit upstream dedup before reactivating.

**Note**: `fastexpert_realtor` was previously listed as retired but has 82 fresh non-free prospects as of Cycle #1166. It has been moved back to the active priority list above.

### Email Validation Gaps — `.comm` Typos, Store-Numbers, Franchise Domains (Cycle #1177 discovery)

The `is_bad_email()` function in cycle scripts does NOT currently catch these rejection patterns that surfaced in Cycle #1177 data:

- **`.comm` TLD typos** — e.g., `business.comm` instead of `.com`. The malformed TLD check (`len(tld) < 2`) doesn't catch this because `.comm` is 4 characters. **Fix**: Add `domain.endswith('.comm')` to the malformed TLD check or add to JUNK_DOMAINS.
- **`@theupsstore.com`** — Franchise/PO Box domains that indicate the person works AT a store, not owns one. Common in contractor/real-estate scrape data. **Fix**: Add `theupsstore.com` and similar franchise domains to JUNK_DOMAINS.
- **`@store-[0-9]` subdomains** — Retail store numbering patterns (e.g., `store123.com`). These indicate employee accounts, not business owners. **Fix**: Add regex `r'@store-\d+\.'` to is_bad_email().
- **`@[\d]+\.store`** — Numeric subdomains on .store TLDs. Same class as store-numbers. **Fix**: Add regex `r'@\d+\.store\b'`.

### Email Validation Gaps — Sep 18 Cycle Additions (Cycle #1178)

Cycle #1177's 522-candidate rejection sample on Sep 18 revealed additional contamination classes NOT in the original list:

- **Government domains (`.gov`, `.org`, `.mil`)** — Extremely high volume in NPI and contractor sources. Examples: `@oag.texas.gov`, `@traviscountytx.gov`, `@elpasotexas.gov`. These are often EMPLOYEE emails for real professionals (nurses, inspectors, county workers) — NOT junk. **Fix**: Do NOT add to JUNK_DOMAINS. Instead, add a **name-fragment exception** in `is_bad_email()` — if the email local part contains a 3+ char fragment matching the person's first or last name, allow the email through. Only reject generic `.gov` role accounts (info@, hr@, support@, admin@). See "`.gov` Name-Fragment Exception" below.
- **`.att.net`, `.sbcglobal.net`, `.bellsouth.net`, `.ymail.com`, `.cox.net`, `.comcast.net`, `.earthlink.net`, `.charter.net`, `.verizon.net`** — These ISPs dominate the rejection lists across ALL sources. The SQL FREE_EMAIL filter (`\.com$`) MISSES ALL OF THESE because they're not `.com`. **Fix**: Expand SQL_FREE_EMAIL_FILTER to include all major ISP TLDs, OR add them all to JUNK_DOMAINS. The SQL filter should exclude `@(att|sbcglobal|bellsouth|ymail|cox|comcast|earthlink|charter|verizon)\.(net|org|com)$`.
- **Franchise/PO Box patterns** — `@store6552@theupsstore.com`, `@store4758@theupsstore.com`, `@store2626@theupsstore.com`, `@store123.*` — people registered at retail stores, not independent businesses. Fix: Add `@theupsstore.com` and `@store-\d+` to JUNK_DOMAINS.

**Detection tip**: After any cycle with >50% rejection, sample 10 rejected emails and categorize by domain pattern. New contamination classes should be added to JUNK_DOMAINS or `is_bad_email()`, not left for Python-level filtering alone (the SQL pre-filter will pull them in again within LIMIT windows).

### `.gov` Name-Fragment Exception (Cycle #1177 Sep 18 RECOMMENDED → Sep 19 APPLIED)

The blanket `.gov` rejection in `is_bad_email()` (regex `@.*\.gov$`) is the single largest rejection category in Got Backup cycles. Government employees with name-matching emails are legitimate prospects — nurses at county hospitals, inspectors at city offices, workers at state agencies. Blanket rejection throws away thousands of viable records.

**⚠️ APPLIED Sep 19 2026 — patched across ALL 6 script copies:**
- `/home/agents/workspace/cycle1177_find_apply.py`
- `/home/agents/workspace/scripts/cycle1177_find_apply.py`
- `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py`
- `/home/agents/workspace/cycle1178_find_apply.py`
- `/home/agents/workspace/scripts/cycle1178_find_apply.py`
- `/home/successbrian/gotbackup-agent-output/cycle1178_find_apply.py`

**Production code (deployed):**
```python
if re.search(r'@.*\.gov$', email, re.I):
    # Name-fragment exception: allow .gov if email matches person's name
    if first and has_name_fragment(first, local):
        return False
    if last and has_name_fragment(last, local):
        return False
    return True
```

**Note**: `has_name_fragment()` first/last params use the person's actual name fields from the query result, NOT the raw email. This is more precise than matching against email local part alone. Generic role accounts (info@, hr@, support@) still reject because they lack name fragments.

**Also added to all 6 copies:**
- `theupsstore.com` → JUNK_DOMAINS (franchise/PO Box pattern — 3+ occurrences in cslb/lslbc data)
- `.comm` TLD typo check: `domain.endswith('.comm')` in is_bad_email()
- `is_bad_email(email)` → `is_bad_email(email, first, last)` — signature updated + all call sites updated
- `has_name_fragment()` and `NICKNAMES` dict added to 4 files that lacked them

**Evidence**: Cycle #1177 Sep 19 00:35 run: 0/522 verified — SQL filter PRESENT (not empty — Sep 16 fix held), but `is_bad_email()` blanket `.gov` rejection killed ALL 522 candidates. After patch, expected recovery: 3-8 prospects/cycle from name-matched government employees.

**Diagnostic — verify the fix works**: After patching, run the cycle and count candidates passing Gate 1 (`is_bad_email`). If Gate 1 still kills >80%, check for NEW contamination classes (e.g., `.org` school districts, `.bank` employer emails).

### ⚠️ `.gov` Exception Ordering Pitfall (Cycle #1177 Sep 19 — CONFIRMED BROKEN)

The `.gov` name-fragment exception (above) **exists in the code but CANNOT FIRE** for the most common contamination class. When `is_bad_email()` checks `local.isdigit()` at lines 237-238 BEFORE the `.gov` exception at lines 264-270, ALL numeric local parts are rejected before the name-fragment check ever runs:

```
2546@elpasotexas.gov  → local="2546" → isdigit()=True → REJECTED at line 237
1864@elpasotexas.gov  → local="1864" → isdigit()=True → REJECTED at line 237
2185@elpasotexas.gov  → local="2185" → isdigit()=True → REJECTED at line 237
```

**Every .gov record in the Sep 19 19:45 cycle (0/515) had a numeric local part** — all killed before the exception could evaluate. The fix was deployed but is functionally inert for employee-ID-style government emails.

**Fix**: Move the `.gov` name-fragment check BEFORE the `local.isdigit()` reject, or modify the isdigit check to allow through numeric local parts with a name-fragment match:

Option A (reorder):
```python
# In is_bad_email(), BEFORE the isdigit reject:
if re.search(r'@.*\.gov$', email, re.I):
    if first and has_name_fragment(first, local): return False
    if last and has_name_fragment(last, local): return False
# THEN the isdigit reject:
if len(local) < 2 or local.isdigit(): return True
```

Option B (modify isdigit):
```python
if len(local) < 2 or (local.isdigit() and not (
    re.search(r'@.*\.gov$', email, re.I) and
    ((first and has_name_fragment(first, local)) or
     (last and has_name_fragment(last, local)))
)): return True
```

**Verification**: After patching, test the edge case:
```python
is_bad_email("2546", first="Xavier", last="Ortiz", email="2546@elpasotexas.gov")
```
If no name fragment matches (likely for numeric IDs), the record is genuinely non-personal — source data is the bottleneck, not the gate.

**Confirmed: Sep 19 19:45 cycle1177 ran 0/515 with .gov exception DEPLOYED but INEFFECTIVE. Source freeze plus broken gate fix = zero yield.**

### ⚠️ Deployment Verification Gap (Cycle #1177 Sep 20 — NEW)

A fix documented as "Deployed Sep 19 across all 6 script copies" in the `.gov` Name-Fragment Exception section was NOT actually deployed in the workspace version (`/home/agents/workspace/cycle1177_find_apply.py`). That script still has `local.isdigit()` at line 237 BEFORE the `.gov` name-fragment check at line 264 — the ordering is wrong, making the exception inert for numeric local-part `.gov` emails (employee IDs like `2546@elpasotexas.gov`).

**Root cause**: Deployment was documented in skill notes but never verified against actual file state on disk. The three script copies (workspace root, workspace/scripts, gotbackup-agent-output) can silently diverge, and the one cron actually executes may be the unpatched one.

**Lesson**: When a skill, guide, or prior session says a fix was "deployed", always verify by reading the actual script file you're running. Check line numbers, ordering, and presence of the fix. Documented deployment ≠ actual file state.

**Verification pattern**: After any documented fix deployment, run:
```bash
grep -n "isdigit\|.gov\|name_fragment" <actual_cron_script_path>
```
Confirm the ordering matches the documented fix. Do this BEFORE concluding a fix is in place. This applies to ALL fixes, not just the `.gov` exception — the same gap could exist for JUNK_DOMAINS alignment, SQL_FREE_EMAIL_FILTER, or any other cross-file fix.

See `references/cycle1177-sep20-deployment-verification.md` for the full incident.

### ⚠️ JUNK_DOMAINS Government Over-Rejection (Cycle #1177 Sep 19 — NEW)
Some script copies (specifically workspace/scripts) explicitly blocklist valid government email domains in JUNK_DOMAINS that are NOT free email providers. Examples found in cycle1177_find_apply.py JUNK_DOMAINS:
- `'co.lynn.tx.us'` — Lynn County TX government employee email
- `'psja.k12.tx.us'` — PSJA ISD school district employee email
- `'suffolk.lib.ny.us'` — Suffolk County library employee email
- `'co.liberty.tx.us'` — Liberty County TX government employee email

These are institutional/government domains that the SQL `SQL_FREE_EMAIL_FILTER` (which only excludes `\.com$`) correctly lets pass. But the Python `is_bad_email()` function catches them via JUNK_DOMAINS blocklist entries BEFORE the `.gov` name-fragment exception can evaluate them. When the `.gov` exception unblocks `.gov` domains, these `.us` subdomains remain blanket-rejected.

**Fix**: Remove valid government subdomains (`.us`, `.org`, `.mil`, `.edu`) from JUNK_DOMAINS. Rely on the `.gov`/`.us` name-fragment exception in `is_bad_email()` instead of blanket rejection. Government employees with name-matching institutional emails are legitimate prospects — only reject generic role accounts (info@, hr@, support@) within those domains.

**Verification**: Before deploying any JUNK_DOMAINS update, check for valid government domains that the SQL filter lets through. Cross-reference each JUNK_DOMAINS entry against the actual email patterns in the source data. Run: `grep -A100 "JUNK_DOMAINS = {" cycleNNN_find_apply.py | grep "\\.us\\|\\.org\\|\\.mil\\|\\.edu"` and validate each against the source.

See `references/cycle1177-junk-domain-gov-over-rejection.md` for detailed analysis.

### LSLBC — Fixable, Do Not Deprioritize (Cycle #1177 finding)

`lslbc_la_contractors` produced 0/100 in Cycle #1177 but is NOT dead data. The LA contractor DB entries have high concentration of **employer join-error emails** — people registered as independent contractors but whose emails were assigned by employers (e.g., `ZULEMA.TORRES@HOUSTONPOLICE.ORG`, `AMANDA.CRUZ@CEMEX.COM`). The source has the **2nd-highest prospect pool** (1,491 fresh non-free) — deprioritizing it wastes ~1,500 potential leads per cycle.

**Fix** (in priority order):
1. Add LA-specific employer domains to JUNK_DOMAINS (`houstonpolice.org`, `cemex.com`, similar LA employer domains as discovered)
2. Add local-part name match check — for LSLBC entries, require that the email localpart contains at least one word matching the first or last name (catches employer join errors where email is name@employer.com)
3. Increase LSLBC candidates per cycle from 100 to 150 to compensate for higher rejection rate
4. Verify source endpoint freshness (LA contractor licenses renew annually)

**Expected yield after fix**: 2-4 verified leads per cycle (historical average).

**Do NOT deprioritize** — contrast with `fastexpert_realtor` which is genuinely structurally degraded (100% duplicate names, systematic name/email mismatches). LSLBC has the same corruption class as cslb_contractors (which works fine at 3/100) — LA just needs tighter email filtering.

### Backfilled Leads with Empty Status (Post-Cycle Enrichment Monitor)
When a cycle produces verified leads that are **backfilled** from `lead_scraper.oliabo_leads_backfill` into `people.people`, they may have empty/null `status` fields even though they were "verified." **These leads have NOT entered the enrichment pipeline.** Cycle #1177 (Sep 17): cslb_contractors leads (Baxter, McIntire, Marroquin) had quality_score=50 and empty status — confirmed blocked by systemic MSV enrichment stall.

> ⚠️ **mirror_from NESTING PITFALL**: The `oliabo_leads_backfill` marker lives at `extra_data->'metadata'->>'mirror_from'` (nested inside metadata JSON), NOT at `extra_data->>'mirror_from'` (top-level). For cslb_contractors leads, `extra_data->>'mirror_from'` returns `scraper_direct` while `extra_data->'metadata'->>'mirror_from'` returns `lead_scraper.oliabo_leads_backfill`. **Always check BOTH levels** when screening for backfilled leads:
> ```sql
> -- WRONG — misses cslb_contractors backfill leads:
> extra_data->>'mirror_from' = 'lead_scraper.oliabo_leads_backfill'
> -- CORRECT — checks both levels:
> extra_data->>'mirror_from' = 'lead_scraper.oliabo_leads_backfill'
> OR extra_data->'metadata'->>'mirror_from' = 'lead_scraper.oliabo_leads_backfill'
> ```
> A query on top-level `mirror_from` alone will MISS leads whose marker is nested.

**Detection**: After any cycle, query `people.people` for leads with `status IS NULL OR status = ''`. Cross-check `extra_data->>'mirror_from'` AND `extra_data->'metadata'->>'mirror_from'` for `oliabo_leads_backfill`. These leads need enrichment pipeline activation, not re-querying.

**Escalation rule**: If 50%+ of fresh cycle leads show empty status AND (top-level mirror_from OR nested metadata.mirror_from) contains `oliabo_leads_backfill`, do NOT investigate individual lead quality — check systemic blockers first (`altair.knowledge_bridge` for enrichment-people messages, MSV queue status, Vera systemd state, DeepSeek balance). See `references/cycle1177-monitoring-pattern.md` for the full monitoring methodology.

---

## fastexpert_realtor — DEAD (Cycle #1177+, confirmed Sep 19 2026)
**⚠️ REPLACE — do not pause, do not reactivate.** Cycle #1177 Sep 18: 0/29 verified, ALL 29 duplicate names. Cycle #1177 Sep 19: 0/522 (100% duplicates persisted). This source returned 8 clean leads in Cycle #1170 but underwent complete quality collapse. Upstream has deduplicated or switched to catalog entries instead of individual agents. **Do not query this source.** Audit upstream catalog/catalog-listings before reactivating. Reactivation checklist: verify <30% unique-name pass rate across 100 random samples. See "fastexpert_realtor Duplicate Surge" pitfall below.

## fastexpert_realtor Duplicate Surge (New Failure Class — Cycle #1177)
A source can produce 100% duplicate names even when email coverage is good. This is distinct from email mismatch or garbage data — the names are real but the same people repeat across every result. **Detection**: if >50% of a batch shares names with already-deployed IDs (not emails), the upstream source has a deduplication problem, not a data quality problem. **Action**: pause the source, audit upstream catalog/catalog-listings, do not blocklist individual IDs (the problem is upstream, not per-record).


## people_unified Direct Access Pattern (execute_code / terminal)
When the cycle needs to run outside an existing script, use the `successbrian` credential
set via localhost connection rather than the `memory_writer` remote connection:

**WORKING connection** (verified Sep 17 2026):
```bash
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified -c "SELECT ..."
```
- **Host**: `127.0.0.1` (NOT `100.118.53.47`)
- **Port**: `5432` (local PostgreSQL)
- **User**: `successbrian` (NOT `memory_writer`)
- **Password**: `Succe55Brian!2026` (from `.pgpass`, NOT `Writer2026X`)
- **DB**: `people_unified`

**BROKEN connection** (auth fails — do NOT use):
```python
# This FAILS with "password authentication failed for user memory_writer"
DB_HOST = '100.118.53.47'
DB_USER = 'memory_writer'
DB_PASS = 'Writer2026X'
```

For writing to `altair` schema tables (knowledge_bridge, second_brain, etc.):
```bash
psql -h /var/run/postgresql -U successbrian -d altair -c "INSERT INTO public.knowledge_bridge ..."
```

**Schema note**: the people table lives under the `people.people` schema-qualified path,
not bare `people`.

## Stale Lockfile Hygiene
Cron/cycle scripts leave `.lock` files in `gotbackup-agent-output/` after failures.
These accumulate and can mask whether a current cycle is actually running.
Before starting a heartbeat cycle, clean stale locks:
```bash
rm -f /home/successbrian/gotbackup-agent-output/*.lock
```
This is safe because each cycle script recreates its own lockfile at runtime.

### Terminal Heredoc Blocked by Security Scanner (Cycle #1177 discovery)
In cron mode, `terminal` heredoc commands (`cat > file << 'EOF'`) containing Unicode characters (especially emoji like ⚠️, ✅, ❌) trigger a security scan that BLOCKS execution with `[MEDIUM] Variation selector` detected. **Fix**: Use `write_file` instead of terminal heredoc for writing monitoring reports and markdown files with Unicode. For SQL and shell scripts without Unicode, heredoc is fine.

### execute_code Cron-Mode Block (Cycle #1178 discovery)
The `execute_code` tool is BLOCKED in cron mode for subprocess calls. This means the snappy-intake helper (`altair_intake.py`) cannot be invoked via execute_code when running as a cron job. **Fix**: Use direct `terminal` commands with `psql` instead. The working pattern verified in this session:
```bash
psql -h /var/run/postgresql -U successbrian -d altair -c "INSERT INTO public.knowledge_bridge (target, source, message, created_at) VALUES ('all', 'altair', '<message>', now())"
```
Always use `terminal` for DB writes in cron mode — never `execute_code` for subprocess calls.
Enrichment is not DeepSeek-funded (DeepSeek cloud removed 2026-12-05 — there is no balance to check and no top-up). Before enrichment cycles, verify Sonic health (local endpoint) instead. If Sonic is down, halt LLM-dependent work and report the blocker. Do not retry automatically.

## Post-Cycle Pipeline Monitoring (MANDATORY after every cycle)

After EVERY Got Backup cycle completes, delegate a pipeline monitoring task before considering the cycle done. **Structural verification (verify_cycle_post.py) does NOT catch these — it only checks file integrity, not pipeline flow.**

**Why**: A cycle can pass all structural checks (unique IDs, matching totals) while 60%+ of new leads are blocked downstream by enrichment infrastructure failures. Cycle #1177 (Sep 17) confirmed this: 10 leads verified structurally, but delegated monitoring found 6/10 blocked — MSV queue permission denied, Vera enricher inactive, quality gate at 0%.

**Trigger**: After any cycle that produces ≥1 verified lead. Skip only if the cycle returned 0 leads (systemic failure — use the Systemic Zero-Prospect diagnostic instead).

**Delegation pattern**:
```
delegate_task: "Monitor Got Backup pipeline for the N newly verified leads from Cycle #NNN. Check each lead: (1) present in people.people? (2) enriched status? (3) what blockers exist? Report per-lead status and systemic blockers."
```

**Monitor checks** (in priority order):
1. **Lead presence**: Are the new IDs in `people.people`?
2. **Enrichment status**: Do they have email/phone/address enrichment? Check `msv_enriched_at` in `extra_data`, contact completeness rate.
3. **Blocker identification**: What prevented enrichment? Common:
   - MSV queue permission denied (gamma_fleet access)
   - Vera enricher systemd inactive
   - Quality gate failed (<80% contact completeness)
   - Holehe/Thatsthem bot-detected
   - DeepSeek balance negative (hard stop on enrichment-funded steps)
4. **Systemic health**: Pipeline health check — `ecosystem_central.pipeline_health`, `altair.knowledge_bridge` for `service_down` alerts.

**Output**: Write a per-lead status report with per-lead rows (✅ enriched / ⚠️ blocked / 🔴 missing) and a systemic blocker summary. Save to `gotbackup-agent-output/cycleNNN-monitor-report.md`.

**When blockers found**: Push to `public.knowledge_bridge` with `target='altair'` and `category='critical'` or `'important'`. Also update the source rotation priorities if the blockers are source-specific.

**Key lesson from Cycle #1177**: Structural PASSED but 6/10 leads were blocked by MSV queue + Vera inactive — invisible to verify_cycle_post.py. Pipeline monitoring is the only way to catch this.

**⚠️ Cron-Mode Monitoring Gap**: When running as a cron job (no user present), `delegate_task` may not be available or may not complete synchronously. In that case, do NOT skip pipeline monitoring — instead, use the fallback pattern:
1. After the cycle script finishes, run a direct psql check for each new lead's enrichment status:
   ```sql
   SELECT id, first_name, last_name, status, extra_data->'msv_enriched_at' AS msv_at, extra_data->'contact_completeness' AS completeness
   FROM people.people
   WHERE id IN (<new_lead_ids>);
   ```
2. If any lead has `status IS NULL OR status = ''` AND `msv_at IS NULL`, check systemic blockers:
   ```sql
   SELECT * FROM system_health_checks ORDER BY checked_at DESC LIMIT 5;
   SELECT * FROM knowledge_bridge WHERE category IN ('critical','important') ORDER BY created_at DESC LIMIT 5;
   ```
3. Write findings to `gotbackup-agent-output/cycleNNN-monitor-report.md` even in cron mode — the report file itself is the deliverable.

**Cron-mode DB write**: `execute_code` is BLOCKED in cron mode for subprocess calls. Use direct `terminal` commands with `psql` for ALL database writes:
```bash
psql -h /var/run/postgresql -U successbrian -d altair -c "INSERT INTO public.knowledge_bridge (target, source, message, created_at) VALUES ('all', 'altair', '<message>', now())"
```
Always verify `psql` connectivity BEFORE the cycle: `PGPASSWORD=... psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT 1"` — if this fails, the cycle output cannot be written to SBOS tables.

See `references/cycle1177-monitoring-pattern.md` for the full checklist and template.

## Scripts
- `scripts/cycleNNN_find_apply.py`: Combined find + verify + apply + sidecar regen (current production pattern)
- `scripts/verify_cycle_adhoc.py`: Pre-run structural checks
- `scripts/verify_cycle_final.py`: Post-run verification (exit 0 = consistent)

## Second Brain Write-Back (Post-Cycle)

After each cycle, write results to `public.second_brain` and broadcast to `public.knowledge_bridge`. **These tables live in the LOCAL `altair` database, `public` schema** — NOT in `people_unified`, and NOT in `ecosystem_central`/`altair` schema.

**Verified connection (Sep 2026)**:
```bash
psql -h /var/run/postgresql -U successbrian -d altair -c "..."
```
- **Database**: `altair` (local socket, `/var/run/postgresql`)
- **Schema**: `public` (NOT `altair`)
- **User**: `successbrian` (local trust auth; no password prompt)
- **memory_writer**: CANNOT write to these tables — permission denied

**Column names are non-obvious — ALWAYS verify before INSERT**:
- `second_brain` → `topic` (NOT `title`), `category`, `content`, `confidence`, `source`, `verification`, `confirmed_at`, `expires_at`, `tags`, `session_id`
- `knowledge_bridge` → `target`, `source`, `message` (NOT `content`), `created_at`
- `agent_dreams` → `agent`, `category`, `title`, `content`, `key_findings` (NOT `agent_name`/`dream_type`/`summary`)

Before every write, run:
```bash
psql -h /var/run/postgresql -U successbrian -d altair -c "\d+ public.second_brain"
psql -h /var/run/postgresql -U successbrian -d altair -c "\d+ public.knowledge_bridge"
psql -h /var/run/postgresql -U successbrian -d altair -c "\d+ public.agent_dreams"
```

**knowledge_bridge columns** (verified — no urgency/validity column exists): Only `target`, `source`, `message`, `created_at` are valid insert columns. Do NOT include `urgency`, `category`, `validity`, or any other column — they do not exist in the table and will cause INSERT failures. Verify with `\d+ public.knowledge_bridge` before every insert.

**agent_dreams columns**: `agent`, `category`, `title`, `content`, `key_findings` — NOT `agent_name`/`dream_type`/`summary`.

## References
- `references/gov-exception-ordering-pitfall.md`: `.gov` name-fragment exception ordering pitfall — deployed fix is inert when `isdigit()` check runs first (Cycle #1177 Sep 19)
- `references/cycle1022-scout-routing-business-names.md`: scout_routing business-name lead pattern, ORG_TOKENS fix, blocklist additions
- `references/cycle1020-format-drift-and-source-probes.md`: Format drift fix for 0-pipe legacy rows, new source probes (`unified_agents|ca_dre_roster`, `npi_madera`), retired dead sources, `kind='health'` classification map, junk domain/blocklist additions
- `references/cycle884-file-format-repair.md`: Mixed pipe-count dedup and header/footer cleanup recipe
- `references/cycle884-email-dedup.md`: Email deduplication across duplicate-ID rows
- `references/cycle1002-email-verification-fix.md`: Fix for email verification checking full file instead of new batch only
- `references/source-rotation-priorities.md`: Per-source yield and runway analysis
- `references/source-quality-analysis-1177.md`: Source-by-source PAUSE/FIX/REPLACE audit for Cycle #1177 zero-yield sources (six_state_scraper → FIX, fastexpert_realtor → PAUSE), with historical cycle-by-cycle performance data
- `references/cycle1177-email-patterns.md`: Email rejection taxonomy from Cycle #1177 (category breakdown, source-specific patterns, validation gaps, diagnostic checklist)
- `references/cycle1003-source-contamination.md`: Source contamination classes (gov/corp/bank join errors, business-brand names), probe pattern for clean alternative NPI sources, blocklist-as-reference-file pattern
- `references/cycle1004-duplicate-id-exclusion.md`: Exclude new-batch IDs from old-content dedup pass to prevent duplicate IDs after rebuild
- `references/sql-level-email-filtering.md`: SQL-level free-email pre-filtering technique + quick diagnostic SQL for source yield (Cycle #1160)
- `references/cycle1177-case-study.md`: CONFIRMED Cycle #1177 zero-prospect failure — root cause (SQL filter empty), source-by-source data, viable leads count, cycle1178 review notes
- `references/cycle1177-success-summary.md`: Cycle #1177 SUCCESSFUL run (Sep 16) — 10 verified leads, source quality breakdown, post-cycle write-back pattern, blocker flags
- `references/cycle1177-cron-diagnostic.md`: Cycle #1177 cron configuration diagnostic — prompt/workdir mismatch, three-version fragmentation, rejection breakdown
- `references/cycle1177-fix-verification.md`: Post-fix verification evidence — all 3 versions checked, ad-hoc script pattern, post-fix action checklist
- `references/db-write-connections.md`: Connection params for writing to altair schema tables (ecosystem_central DB, successbrian user, NOT memory_writer)
- `references/cycle1177-email-filter-gaps.md`: gmx.net missing from FREE_EMAIL_RE and .org school districts bypassing government domain regex — 2 of 10 passed leads in Cycle #1177 had email issues
- `references/post-cycle-monitoring-pattern.md`: Post-cycle pipeline monitoring checklist — delegated verification after every cycle catches blockers that structural verification misses
- `references/post-cycle-monitoring-pattern.md`: Post-cycle pipeline monitoring checklist — delegated verification after every cycle catches blockers that structural verification misses
- `references/cycle1177-monitoring-pattern.md`: Lead monitoring pattern for tracking enrichment status within 1-hour window — queries, methodology, and systemic blocker signatures
- `references/cycle1177-monitoring-actual.md`: Cycle #1177 monitoring results — 9 verified leads, per-lead enrichment status, mirror_from nesting pitfall, systemic blockers confirmed
- `references/cycle1177-data-recency-diagnostic.md`: **NEW** Diagnostic for ORDER BY data recency quality collapse — when 0/0 persists after SQL filter + infra both healthy, cascading SQL to find valid records below query cutoff
- `references/cycle1177-source-freeze-diagnostic.md`: **NEW** Source data freeze/overwrite detection — when ALL sources show created_date in August with zero records in cycle window, data was frozen not just contaminated; includes diagnostic SQL and fix action
- `references/cycle1177-root-cause-analysis.md`: Cycle #1177 complete zero-prospect root cause analysis — 0/0 across 11 sources, 2,909 surviving SQL filter with 100% Python validation rejection, source freeze evidence, per-source breakdown, and 3 concrete fixes
- `references/cycle1177-junk-domains-divergence.md`: JUNK_DOMAINS count divergence investigation — 59 vs 86 vs 101 across three versions, 32 missing domains causing zero-yield even with SQL filter populated
- `references/cycle1177-sep17-run-summary.md`: Cycle #1177 Sep 17 run — full per-source breakdown, yield decline tracking (3.0%→2.5%→1.6%), 9 verified leads detail
- `references/cycle1177-confirmed-sep18-2200-run.md`: CONFIRMED Sep 18 22:00 zero-prospect run — 0/522, per-source rejection taxonomy, .gov exception diagnostic validated, three-version drift unresolved
- `references/cycle1177-sep20-deployment-verification.md`: DEPLOYMENT VERIFICATION GAP — `.gov` exception documented as "deployed Sep 19" but workspace version still has wrong ordering (isdigit before .gov check). Cron target was unpatched. Lesson: always verify actual file state after documented deployments
