# That's Them Slow Scraper — Watchdog Pattern

Applies to: `thatsthem_slow_scraper.py` on Alpha (K11, Tailscale 100.118.53.47).
Purpose: 1 req/min reverse phone lookup for tracey_biller leads via thatsthem.com.

## Quick Status Check

```bash
# Use exact pattern — pgrep substring matches thatsthem_scraper.py (systemd)!
pgrep -f "thatsthem_slow_scraper\.py" && echo "RUNNING" || echo "DEAD"

# Check recent output
tail -10 /home/successbrian/thatsthem_alpha.log
```

## Triage: alive + "Pending leads: 0" — bug or genuine exhaustion?

`pgrep` alive AND the log repeating `No pending leads found. Sleeping 60s...` is **not always a failure**. Before restarting or assuming one of the failure modes below, decompose the source queue into three states:

1. **Genuine exhaustion** — every eligible lead already carries the completion marker.
2. **Eligibility gap** — leads remain, but all fail a fetch requirement (e.g. NULL `last_name` blocks a name-based reverse lookup).
3. **Stale filter** — data migrated to a new source prefix the scraper's `IN (...)` list no longer matches. **Check the new-prefix rows actually contain the required data (phones) before widening the filter** — a prefix migration that strips phones yields nothing for a phone-reverse-lookup scraper.

Decomposition query (run against the live DB, `-h 100.118.53.47`):

```sql
SELECT
  count(*) AS total,
  count(*) FILTER (WHERE primary_email IS NOT NULL) AS has_email,
  count(*) FILTER (WHERE primary_email IS NULL
                   AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id=p.id)) AS no_email_has_phone,
  count(*) FILTER (WHERE primary_email IS NULL
                   AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id=p.id)
                   AND extra_data::text LIKE '%thatsthem_scraped%') AS already_scraped
FROM people.people p
WHERE p.source LIKE '%tracey_biller%';
```

If `no_email_has_phone > already_scraped`, run the scraper's exact fetch WHERE clause and count NULL-name rows — if the surplus is all `last_name IS NULL`, that's an eligibility gap, not a bug.

**Real case (Aug 21, 2026):** scraper alive 25h+, logging `No pending leads found` every 60s. Correct — NOT stuck. 11,778 phone-only tracey_biller leads → 11,711 (99.4%) already `thatsthem_scraped`; the 67 remaining all had `last_name IS NULL`; and `migrated_clean:tracey_biller:*` (55,445 rows) had **0 phones** (stripped in migration), so a stale-filter read would have been a false lead. Verdict: queue genuinely exhausted — leave running (harmless) or shut down; no restart needed.

## Restart Command

```bash
# On Alpha (this machine): --immediate flag (no 60-min delay)
# IMPORTANT: do NOT wrap in nohup/disown/setsid/`&` — the terminal tool rejects
# shell-level background wrappers. Use terminal(background=true) instead:
python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate >> /home/successbrian/thatsthem_alpha.log 2>&1
```
Run via `terminal(command="...", background=true)`. This is a 24/7 daemon, so `notify_on_complete=true` is NOT appropriate (it never exits). After starting, verify the new PID and that it's advancing with `pgrep -f "thatsthem_slow_scraper\\.py"` + `tail -5 /home/successbrian/thatsthem_alpha.log`.

## Failure Modes

### 1. Silent DB Connection Failure

**Symptom:** Log shows "Pending leads: 0" and "Estimated time: 0 minutes" but the count query in the DB returns thousands.

**Root Cause:** The `sql()` helper catches ALL exceptions and returns `[]`. If the DB connection fails (wrong host, missing `.pgpass` entry, password mismatch), the count returns `[]` → `pending = 0` — the scraper loops forever finding nothing, with no error logged.

**Detection:**
```bash
# Run the count query directly to get the real number
psql -h 100.118.53.47 -U successbrian -d people_unified -t --csv -c "
SELECT COUNT(*) FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
  AND p.primary_email IS NULL
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
  AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
  AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%thatsthem_scraped%');
"
# If this returns thousands but the log says 0 → DB auth fix needed
```

**Fix (corrected Aug 31, 2026):** `successbrian@100.118.53.47` auth is BROKEN (stale `.pgpass` password — `FATAL: password authentication failed`). Do NOT try to repair the `successbrian` `.pgpass` entries. The canonical working credentials for `people_unified` (used by every working `~/oliabo/*.py` script) are:

```
host=127.0.0.1 dbname=people_unified user=memory_writer password=Mem0ry_Wr1t3!2026
```

So the real fix is to patch the script's config block, NOT `.pgpass`:

```python
DB_NAME = "people_unified"
DB_USER = "memory_writer"      # was "successbrian" (auth broken)
DB_HOST = "127.0.0.1"          # was "100.118.53.47" (auth broken)
```

`127.0.0.1:5432:people_unified:memory_writer` is already in `~/.pgpass`, so `psql -w` picks it up with no code change beyond the two constants. Verify with `--dry-run` (must print `Pending leads:` WITHOUT an auth error) before restarting the daemon.

### 2. Count Query vs Fetch Query Mismatch

**Symptom:** Log shows "Pending leads: 2420" then immediately "No pending leads found. Sleeping 60s..." — contradictory.

**Root Cause (Aug 10, 2026):** `get_next_lead()` had `AND p.msv_date IS NULL` but the count query did NOT. All 2,420 leads had `msv_date` set, so the count said 2,420 but the fetch returned 0. The `msv_date IS NULL` line was removed from `get_next_lead()`.

**Detection:** Run the fetch query directly and compare with the count:
```bash
psql -h 100.118.53.47 -U successbrian -d people_unified -t --csv -c "
SELECT p.id, p.first_name, p.last_name FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
  AND p.primary_email IS NULL
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
  AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
  AND (p.extra_data IS NULL 
       OR NOT (p.extra_data::text LIKE '%reverse_lookup%' 
               AND p.extra_data::text LIKE '%\"email_found\": true%')
       OR p.extra_data::text NOT LIKE '%thatsthem_scraped%')
ORDER BY p.id LIMIT 3;
"
```

### 3. pgrep Substring Matching

**Symptom:** `pgrep -f thatsthem_slow_scraper` returns PIDs even when the slow scraper is dead.

**Root Cause:** Systemd runs three `thatsthem_scraper.py` services (geographic MSV scrapers at `/home/people_enricher/scrapers/msv/thatsthem_scraper.py`). `pgrep -f` does substring matching, so `thatsthem_slow_scraper` matches `thatsthem_scraper`.

**Fix:** Always use `pgrep -f "thatsthem_slow_scraper\.py"` (exact pattern with dot-escaped extension).

**Second failure mode (Aug 31, 2026 — self-match of the `terminal` wrapper):** when you run `pgrep -af "<pattern>"` through the `terminal` tool, the pattern string is embedded in the shell's own command line (`/usr/bin/bash -c ... eval 'pgrep -af "<pattern>"'`), so `pgrep -f` matches its OWN wrapper shell and reports a spurious `/usr/bin/bash` PID even when the real process is dead. **Fix:** anchor the pattern so it can't match the wrapper — `pgrep -af "^python3.*thatsthem_slow_scraper"` (or `^/usr/bin/python3`) — or pipe the output through `| grep python3`. The wrapper always starts with `/usr/bin/bash`, so anchoring on the interpreter path disambiguates.

### 4. Same-Lead Retry Loop (HTTP Timeout)

**Symptom:** Log shows the same lead checked repeatedly (e.g., "Checking: Annette Parsons" 3+ times in a row).

**Root Cause:** `search_thatsthem()` has a 30s HTTP timeout. If thatsthem.com is slow/unreachable, the request times out, the except block catches all exceptions silently, and the result has `status: "ok"` with no data. `store_result()` marks the lead but doesn't record a failure — `get_next_lead()` can still return the same lead if the extra_data condition isn't met.

**Detection:** Check for repeated identical "Checking:" lines in the log.

### 5. Exclusion Predicate Broken OR-Logic (the ACTUAL dead-walker cause, Aug 13 2026)

**Symptom:** Same lead (lowest `p.id` among eligible) re-checked every minute for 20+ hours, all-zero counters. `pgrep` shows a valid PID — the process is "running" but never advances.

**Root Cause — a code bug, NOT a network timeout.** `get_next_lead()`'s WHERE clause had:

```sql
AND (p.extra_data IS NULL
     OR NOT (p.extra_data::text LIKE '%reverse_lookup%'
             AND p.extra_data::text LIKE '%"email_found": true%')
     OR p.extra_data::text NOT LIKE '%thatsthem_scraped%')
```

The third `OR ... NOT LIKE '%thatsthem_scraped%'` branch is true for **every** already-scraped lead (they contain `thatsthem_scraped`, so `NOT LIKE` is false only for a marker pattern that never exists the way the branch tests it — combined with the second branch also being true because `reverse_lookup`/`email_found:true` is absent). The OR-chain therefore never excludes a scraped lead. `store_result()` writes `thatsthem_scraped` into `extra_data` after every cycle, but `get_next_lead()` never actually filters on it. Result: the scraper re-selects the same lowest-ID scraped lead every 60s forever. On Aug 13 there were 9,330 already-scraped leads and 2,384 genuine pending — all 2,384 were being starved.

**Detection (definitive):**
1. `tail -20 /home/successbrian/thatsthem_alpha.log | grep "Checking:" | sort | uniq -c` → one name/phone with 10+ consecutive hits.
2. Confirm the pinned lead already carries the marker:
```bash
psql -h 100.118.53.47 -U successbrian -d people_unified -t -c "
SELECT p.id, p.first_name, p.last_name, (p.extra_data::text LIKE '%thatsthem_scraped%') AS scraped
FROM people.people p WHERE p.first_name='<fn>' AND p.last_name='<ln>' AND p.source LIKE 'tracey_biller%';"
```
If `scraped = t` while the scraper still "Checking:" that lead → broken exclusion predicate confirmed.

**Fix (applied Aug 13, 2026):** replace the entire OR-chain with the single correct exclusion:
```sql
AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%thatsthem_scraped%')
```
Then `pkill -f "thatsthem_slow_scraper\\.py"` and restart. Verify forward progress by confirming the next few "Checking:" lines are DISTINCT leads.

**Verification invariants (run against live DB):**
1. Lowest-ID lead the fixed predicate selects has `scraped = f`.
2. Zero already-scraped leads leak through the predicate.
3. `pending == total_eligible − already_scraped` (count integrity).

## Health Check Beyond pgrep — The Statistics Block

**pgrep alone is insufficient.** A scraper can show as running via `pgrep` but be completely stuck — producing zero results while looping on the same lead for 24+ hours with 1,400+ requests. The definitive health check is the **statistics block** logged periodically by the scraper.

**Check for forward progress:**

```bash
# 1. Is the process alive?
pgrep -f "thatsthem_slow_scraper\\.py"

# 2. Is it making forward progress? (the REAL health check)
grep "SCRAPER STATISTICS" /home/successbrian/thatsthem_alpha.log | tail -2
# Look for: Emails found, Phones found, Addresses, Relatives
# If ALL are 0 after 100+ requests → STUCK, kill and restart

# 3. Is it stuck on the same lead? (confirms the stuck diagnosis)
tail -20 /home/successbrian/thatsthem_alpha.log | grep "Checking:" | sort | uniq -c
# If the same name+phone appears 10+ times consecutively → stuck in retry loop
```

**Red flags — kill and restart immediately:**
- Statistics block shows `Requests: 100+` with ALL result fields = 0
- Same lead appears 10+ consecutive times in log
- Runtime > 1 hour with 0 results across all categories

**This is distinct from "process dead" — it's "process alive but frozen."** The fix is `pkill -f "thatsthem_slow_scraper\\.py"` followed by restart. The stuck state is a code-level issue (HTTP timeout loop, unparseable page), not a crash — the process never exits, it just spins.

**Real case (Aug 11, 2026):** The scraper ran for 24+ hours with 1,400+ requests, pinned on "Annette Parsons (nashville, LA)" for the entire run. Statistics block showed 0 results across all categories. pgrep returned a valid PID. The scraper was "running" but producing nothing. Fresh restart picked up the same stuck lead immediately.

**Root cause clarified (Aug 13, 2026):** This was failure mode #5 — the broken OR-logic exclusion predicate, not a parser issue. The same "Annette Parsons" was pinned because she is the lowest `p.id` among the 9,330 already-scraped leads that the broken predicate failed to exclude. The fixed predicate eliminated the loop and the scraper began advancing through distinct pending leads immediately.

## Recovery-Rate Check — `thatsthem_scraped` means "attempted", NOT "found email" (Aug 31, 2026)

"Queue exhausted" answers whether the scraper *has work left*, but NOT whether the work it did was *productive*. The `thatsthem_scraped` marker is written on **every** attempt regardless of whether an email was recovered. Measure recovery before deciding "leave running (harmless)":

```sql
SELECT
  count(*) FILTER (WHERE primary_email IS NOT NULL) AS tb_with_email,
  count(*) FILTER (WHERE primary_email IS NULL AND extra_data::text LIKE '%thatsthem_scraped%') AS scraped_still_no_email
FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii','tracey_biller:hot_list','tracey_biller:nutrition_networkers');
```

**Real case (Aug 31, 2026):** 19,142 tracey_biller leads. 6,929 have email (from ALL enrichment sources, not just thatsthem). **11,713 were `thatsthem_scraped` and still have `primary_email IS NULL`** — a 0% recovery rate for the reverse lookup. That's Them produced no usable emails from ~11.7K reverse lookups.

**Decision rule:**
- exhausted + **0% recovery** = dead-end source → **retire/repower the scraper**, not "leave running (harmless)".
- exhausted + high recovery = healthy, leave running.

The existing "genuine exhaustion" verdict (Aug 21) said "leave running (harmless) or shut down" — the Aug 31 recovery measurement upgrades that: when recovery is 0%, "leave running" quietly wastes a process slot and the 1 req/min IP rhythm on a source that has never produced an email.
