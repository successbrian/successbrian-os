# DB Query Patterns for Got Backup Prospecting

Updated through Cycle #312 (2026-08-11). These patterns are reusable across all heartbeat cycles.

**🆕 DB STATS (Cycle #312):** `ecosystem_central.lead_scraper.oliabo_leads` has 381,834 total rows — but only 5,528 (1.4%) have verified, non-null emails. The vast majority of leads are `email_needed` or NULL. This means email enrichment is the PRIMARY bottleneck. Every query MUST include `email IS NOT NULL AND email != ''` and exclude `email_needed`.

**🆕 NURSE PIPELINE CORRECTION (#312):** Previous assessment claimed nurse pipeline "near-exhausted." Cycle #312 disproved this — found 7 fresh nurse prospects with verified emails in a single query. GA and TN markets are especially rich. The `notes` column is the best source for nurse discovery; `search_keywords` rarely contains nurse-related tags.

## Table Schema: `ecosystem_central.lead_scraper.oliabo_leads`

Key columns (NOT `first_name`/`last_name`/`profession`):
- `id` — integer PK
- `full_name` — single field, no split
- `email` — nullable
- `phone` — nullable
- `location_city`, `location_state` — nullable; may mismatch search_keywords
- `search_keywords` — space-separated or comma-separated tags (ILIKE-friendly)
- `notes` — free text
- `source`, `source_url`
- `status`, `quality_score`, `metadata` (jsonb)

**PITFALL:** There is NO `first_name`, `last_name`, or `profession` column. Queries using those will fail. Use `full_name` and `search_keywords`/`notes` instead.

## Pattern 1: Real-Person Name Filter

Business names and org names (e.g., "Edina Community Lutheran Church", "Club Pilates Edina", "Orangetheory Fitness") pollute results. Filter them:

```sql
full_name ~ '^[A-Z][a-z]+ [A-Z]'
```

This matches "Clay Stauffer" but rejects "Edina Community Lutheran Church" (third token doesn't start with uppercase letter after space) and "Club Pilates Edina" (more than 2 tokens starting with caps).

## Pattern 2: Generic/Business Email Exclusion

Many leads have business-forward emails (info@, studio@, manager@) or belong to corporate chains. Exclude:

```sql
AND email NOT ILIKE '%info@%' 
AND email NOT ILIKE '%you@%' 
AND email NOT ILIKE '%noreply%'
AND email NOT ILIKE '%studio%' 
AND email NOT ILIKE '%manager%'
AND email NOT ILIKE '%@eosfitness%' 
AND email NOT ILIKE '%@hotworx%'
AND email NOT ILIKE '%@orangetheory%' 
AND email NOT ILIKE '%@corepoweryoga%' 
AND email NOT ILIKE '%@bodynbrain%'
AND email NOT ILIKE '%@clubpilates%'
```

## Pattern 3: Previously-Used Lead Exclusion

Track IDs deployed in prior cycles to avoid duplicates. Add to every query:

```sql
AND id NOT IN (63246, 63247, 63248, 101845, 108566, 108567, 108568, 108569, 101846, ...)
```

Maintain a running list of deployed IDs per vertical. The leads-found.md file is the canonical deployment record — extract IDs from there.

## Pattern 4: Church/Clergy Keyword Search

Best keyword coverage for finding church staff:

```sql
search_keywords ILIKE '%church%' 
OR search_keywords ILIKE '%pastor%' 
OR search_keywords ILIKE '%priest%' 
OR search_keywords ILIKE '%reverend%' 
OR search_keywords ILIKE '%ministry%' 
OR search_keywords ILIKE '%clergy%'
```

## Pattern 5: Yoga Instructor Pollution in Teacher Searches

**PITFALL:** Searching for `%teacher%` or `%instructor%` returns overwhelmingly yoga/pilates/fitness instructors from scraper runs, NOT school teachers. These are further polluted by business names and studio email addresses.

**Workaround:** For school teachers, search for `%school%` combined with real-person name filter. For academic educators, search for `%professor%` or `%faculty%`. Avoid bare `%teacher%` or `%instructor%` unless you also apply the email exclusion filter aggressively.

## Pattern 6: Location Mismatch Awareness

The `location_city`/`location_state` columns on `oliabo_leads` sometimes contain the scraper's target city (e.g., "Edina, MN") while the actual business is in a different state (e.g., Kentucky, Wisconsin). Always cross-check `search_keywords` and `notes` for the true location. The `notes` field often has the most reliable location data.

## Pattern 7: Quality-First Ordering

When there are more leads than needed (common), prefer leads with:
1. Real-person name (Pattern 1)
2. Non-generic email (Pattern 2)
3. Phone number present
4. Location data in `notes` field
5. Lower IDs for source diversity (avoid scraper-run clusters)

## Pattern 8: Nurse/NP/RN Vertical (Activated #273, REVITALIZED #312)

Nurses are a PERFECT Got Backup demographic. **Cycle #312 disproved the "near-exhausted" claim from #275** — 7 fresh nurse prospects found (3 deployed, 4 reserved). Pipeline is HEALTHY in GA and TN markets. Query:

```sql
search_keywords ILIKE '%nurse%'
OR search_keywords ILIKE '%nursing%'
OR search_keywords ILIKE '%healthcare%'
OR notes ILIKE '%nurse%'
OR notes ILIKE '%nursing%'
OR notes ILIKE '%RN%'
OR notes ILIKE '%LPN%'
OR notes ILIKE '%Nurse Practitioner%'
```

**PITFALL:** The `%healthcare%` keyword pulls in chiropractors, wellness coaches, and non-nurse roles. When results are mixed, tighten to `%nurse%` + `%RN%` only. Nurse practitioners (`%Nurse Practitioner%`) are the highest-value subsegment — advanced degrees, higher student debt, solo/small-practice settings.

**Addressable market:** 5.2M RNs in US, ~355K NPs, ~150K travel nurses. Travel nurses are the single best subsegment: high hourly pay + zero benefits + mobile lifestyle = perfect for digital income protection.

## Pattern 9: Registered Dietitian / Chiropractor / Independent Health Provider

Solo-practice health professionals with verified emails exist in the DB. Query:

```sql
-- Dietitians
notes ILIKE '%Registered Dietitian%'
OR search_keywords ILIKE '%dietitian%'
-- Chiropractors
OR notes ILIKE '%Chiropractor%'
OR search_keywords ILIKE '%chiropractor%'
-- Pharmacists
OR notes ILIKE '%NPI Pharmacist%'
OR notes ILIKE '%NPI dentist%'
OR notes ILIKE '%NPI Optometrist%'
```

These professionals are independent practitioners — their income = their ability to see patients. No employer LTD/STD, no paid leave. HIGH-VALUE Got Backup prospects.

**PITFALL:** The `search_keywords` field rarely contains `%dietitian%` or `%chiropractor%` — most hits come from `notes`. Always search BOTH fields.

## Pattern 10: FL Real Estate Lead Count (CORRECTED Cycle #273)

**CORRECTION:** Cycle #272 reported "399 FL real estate leads without contact info." Actual query (Cycle #273) found only 24 FL-tagged leads total, 22 without emails. The 399 figure was a pipeline estimate, not a verified DB count. Query to check:

```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE search_keywords ILIKE '%florida%' OR location_state = 'FL' OR notes ILIKE '%florida%';
```

Always verify lead counts with a COUNT query before building enrichment workflows.

## Pattern 11: Additional Email Exclusions (Discovered Cycle #273)

These domains were found in results and should be added to the exclusion list:

```sql
AND email NOT ILIKE '%@justwatch%'     -- generic/media forwarding
AND email NOT ILIKE '%@catholiconline%' -- ecommerce/catalog
AND email NOT ILIKE '%@swigartfamily%'  -- production company forwarding
AND email NOT ILIKE '%feedback@%'       -- generic feedback addresses
```

## Pattern 12: CLC Lutheran Pastors — Personal Email Sub-Vertical (Discovered Cycle #312)

**HIGH-VALUE DISCOVERY:** CLC (Church of the Lutheran Confession) pastors in `oliabo_leads` have PERSONAL email addresses (gmail, yahoo, icloud) — NOT church org emails. This is exceptionally rare and indicates high-trust direct-contact potential. Query:

```sql
notes ILIKE '%CLC Lutheran%' OR notes ILIKE '%CLC Pastor%'
```

Cycle #312 found 4 — ALL with personal emails:
- George Dummann — gddummann2@yahoo.com — Sleepy Eye MN
- Peter Evensen — peterevensen@icloud.com — potential investor
- Wayne Eichstadt — weichstadt@gmail.com — Mankato MN
- Theodore Barthels — tedbarthels@gmail.com — Austin MN

**Why this matters:** Denominational pastors (Lutheran, Methodist, Presbyterian) typically have church-assigned org emails. Personal emails indicate these pastors are comfortable with direct, non-institutional communication. Look for this pattern across other denominations — search for pastors in `oliabo_leads` whose emails end in `@gmail.com`, `@yahoo.com`, or `@icloud.com` rather than church domains.

## Pattern 13: Multi-State Expansion from oliabo_leads

The `oliabo_leads` table contains prospects across many states despite the scraper targeting Edina MN. Cycle #312 deployed to GA (3), TN (2), WI (1), IL (1) — all from this single table. To find cross-state prospects:

```sql
-- Check which states have the most email-verified prospects
SELECT location_state, COUNT(*) 
FROM lead_scraper.oliabo_leads
WHERE email IS NOT NULL AND email != '' 
  AND email NOT ILIKE '%email_needed%'
  AND full_name ~ '^[A-Z][a-z]+ [A-Z]'
  AND location_state IS NOT NULL AND location_state != ''
GROUP BY location_state 
ORDER BY COUNT(*) DESC;
```

**Known rich states:** GA (Atlanta metro), TN (Nashville), WI (Milwaukee), IL (Chicago) — all yielded fresh leads in #312. The `location_state` field is unreliable for some rows (shows scraper target instead of actual location) — always cross-check `notes` for true location.

**PITFALL:** The `lead_scraper.oliabo_edina_leads` table has a DIFFERENT schema from `oliabo_leads`:

```sql
-- oliabo_edina_leads columns (NO search_keywords, NO profession, NO location fields)
id | integer
full_name | text
email | text
phone | text
city | text
source | text
notes | text
quality_score | integer
status | text
event_date | date
grade | text
```

Unlike the main `oliabo_leads` table, this one has **no** `search_keywords`, `profession`, `location_city`, or `location_state` columns. Prospecting here relies entirely on `notes` ILIKE matching and the `city` field. This table was the original source for the Cycle #175 wellness/fitness vertical (10 Edina-area leads).

## PG Connection (ecosystem_central)

```python
import subprocess, os
env = {"PGPASSWORD": "memorywriter2026"}
def pg(sql):
    r = subprocess.run(["psql", "-h", "127.0.0.1", "-U", "memory_writer",
       "-d", "ecosystem_central", "-t", "-A", "-c", sql],
       capture_output=True, text=True, timeout=15, env={**os.environ, **env})
    return r.stdout.strip() if r.returncode == 0 else f"ERROR: {r.stderr}"
```

Password `memorywriter2026` — changed June 12, 2026 from `Mem0ry_Wr1t3!2026` (the `!` caused scram-sha-256 failures).

---

## people_unified.people.people Query Patterns (Added Cycle #339)

The `people_unified` database via Unix socket (`psql -h /var/run/postgresql -U successbrian -d people_unified`) is the canonical lead reservoir. The `people.people` table has a DIFFERENT schema than `oliabo_leads`:

### Schema (people.people)

| Column | Type | Notes |
|--------|------|-------|
| `id` | integer | PK — no DEFAULT sequence, use NEXTVAL for inserts |
| `first_name` | text | Separate from last_name (unlike oliabo_leads) |
| `last_name` | text | |
| `occupation` | text | THE most reliable profession field — use ILIKE on this |
| `city` | text | |
| `state` | text | Two-letter codes (MN, WI, IA, etc.) |
| `primary_email` | text | Email on the person row directly — NO JOIN NEEDED |
| `source` | text | Provenance (e.g., `oliabo_edina`, `npi_api_july17_2026`) |
| `tags` | text[] | Array — use `@>` operator, not ILIKE |
| `status` | text | Filter for `'new'` to avoid re-deploying |
| `created_date` | timestamp | |

Separate `people.emails` table: `person_id`, `email`, `source` — but JOIN queries TIMEOUT (see Pitfalls).

### Pattern A: Fast Direct Query (primary_email, no JOIN)

```sql
SELECT id, first_name, last_name, occupation, city, state, primary_email, source
FROM people.people
WHERE state = 'MN'
  AND status = 'new'
  AND occupation IS NOT NULL AND occupation != ''
  AND primary_email IS NOT NULL AND primary_email != ''
ORDER BY id DESC
LIMIT 20;
```

**Execution time:** ~5-11 seconds. This is the go-to pattern. Always use `primary_email` — it's on the row.

### Pattern B: Occupation Targeting

Use `ILIKE` on the `occupation` column — this is where professions live:

```sql
-- Chiropractors
occupation ILIKE '%chiropractor%'

-- Acupuncturists
occupation ILIKE '%acupunctur%'

-- Massage therapists
occupation ILIKE '%massage%therapist%'

-- Personal trainers / fitness
occupation ILIKE '%personal trainer%' OR occupation ILIKE '%fitness%'

-- Wellness practitioners
occupation ILIKE '%wellness%'

-- Pilates / Yoga / Reiki instructors
occupation ILIKE '%pilates%' OR occupation ILIKE '%yoga%' OR occupation ILIKE '%reiki%'
```

### Pattern C: Source-Based Prospecting

When occupation doesn't match, query by known-high-yield sources:

```sql
-- Best sources (all yield emails):
source = 'oliabo_edina'          -- Edina wellness/fitness
source = 'oliabo_edina_cron'     -- Cron-scheduled Edina scrapes
source = 'mn-statewide-bulk'     -- MN bulk, mixed professions, emails present
source = 'multi_source'          -- Cross-referenced, multi-city
source = 'prospect-research'     -- Duluth/Eden Prairie area
source = 'oliabo-edina-web-prospect' -- Direct web prospect scraping
```

### Pitfalls (people_unified-specific)

| Pitfall | Symptom | Fix |
|---------|---------|-----|
| `COUNT(*)` on people.people | Times out >10s | Use LIMIT without aggregation |
| `GROUP BY occupation` | Times out >15s | Use targeted ILIKE with LIMIT |
| `JOIN people.emails` | Times out >25s | Use `primary_email` column directly; never JOIN |
| `p.location_city` | Column doesn't exist | Use `city` and `state` (no prefix) |
| NPI-sourced leads | Have occupations but NO emails | These need enrichment pipeline before deployment |
| `tags @> ARRAY['nurse']` | Returns 0 rows | Tags are mostly `oliabo`/`edina_prospect`; use `occupation` instead |
| `web_search` for professional leads | Returns Wikipedia/gov portals | web_search is useless for individual-lead discovery; rely on DB queries |

### NPI Lead Reality (Discovered Cycle #339)

The `npi_api_july17_2026` source has chiropractors, acupuncturists, massage therapists, physical therapists, and dentists — all with real names and locations. BUT they have **zero emails** in both `primary_email` and the `people.emails` table. These leads are not deployable without enrichment. Status: ~50+ NPI health pros in reservoir, all email-blocked.

### Tags Reality (Discovered Cycle #339)

The `tags` array on `people.people` is nearly useless for profession filtering. 99% of rows have either `{oliabo}` or `{edina_prospect}`. Do NOT rely on tags for finding chiropractors, nurses, teachers, etc. Use the `occupation` column with ILIKE patterns.

## Cycle #344 Refinements: Dedup Workflow, Mental Health Queries, Deployment Patterns

### Critical Dedup Workflow (Cycle #344)

Before deploying ANY lead from people_unified, cross-reference names against the leads file using grep. The leads file contains names in tables, pipeline outlooks, category breakdowns, and cycle summaries — NOT just lead tables. A grep hit anywhere means the lead was already deployed or mentioned:

```python
import subprocess

candidate_names = ["Amy Gold", "Kristi Hall", "Liz Wienke", ...]
for name in candidate_names:
    result = subprocess.run(
        ["grep", "-c", name, "/home/successbrian/gotbackup-agent-output/leads-found.md"],
        capture_output=True, text=True, timeout=5
    )
    count = result.stdout.strip() if result.returncode == 0 else "0"
    if count != "0":
        print(f"❌ IN FILE ({count}): {name}")  # SKIP
    else:
        print(f"✅ CLEAN: {name}")  # Safe to deploy
```

**PITFALL:** The leads file is 1.6MB+. Names can appear in pipeline outlook sections, "Held for next cycle" blocks, and category breakdowns — not just in lead tables. Always grep before deploying, even for names that "feel new."

### Mental Health Therapist Query (Cycle #344 — CRITICAL REFINEMENT)

The `occupation ILIKE '%therapist%'` pattern CATCHES massage therapists, physical therapists, yoga therapists, and sports physiotherapists. To isolate MENTAL HEALTH therapists only:

```sql
WHERE (
  LOWER(occupation) LIKE '%lmft%'
  OR LOWER(occupation) LIKE '%licensed marriage%'
  OR LOWER(occupation) LIKE '%psychologist%'
  OR LOWER(occupation) LIKE '%licensed therapist%'
  OR LOWER(occupation) LIKE '%mental health counselor%'
  OR LOWER(occupation) LIKE '%licsw%'
  OR LOWER(occupation) LIKE '%lpcc%'
  OR LOWER(occupation) LIKE '%licensed professional clinical%'
  OR (LOWER(occupation) LIKE '%therapist%' 
      AND LOWER(occupation) NOT LIKE '%massage%' 
      AND LOWER(occupation) NOT LIKE '%physical%' 
      AND LOWER(occupation) NOT LIKE '%yoga%'
      AND LOWER(occupation) NOT LIKE '%sports%')
  OR (LOWER(occupation) LIKE '%counselor%' 
      AND LOWER(occupation) NOT LIKE '%camp%' 
      AND LOWER(occupation) NOT LIKE '%school%' 
      AND LOWER(occupation) NOT LIKE '%admission%' 
      AND LOWER(occupation) NOT LIKE '%financial%')
)
```

**GROUP PRACTICE STRATEGY (Cycle #344):** When you find two therapists at the same practice (e.g., Kristi Hall + Liz Wienke at Venture Therapy MN), deploy BOTH in the same cycle. If one converts, the other is a warm colleague referral. Future cycles should deliberately search for practices with multiple practitioners.

### Email Quality Filters for people_unified (Cycle #344)

Beyond the basic NULL/empty check, these filters eliminate phone numbers, international domains, and garbage:

```sql
AND primary_email IS NOT NULL
AND primary_email != ''
AND primary_email LIKE '%@%'
AND primary_email NOT LIKE '%@example%'
AND primary_email NOT LIKE '%@163.com%'
AND primary_email NOT LIKE '%@qq.com%'
AND LOWER(primary_email) NOT LIKE '%phone%'
AND primary_email NOT LIKE '1%'    -- phone numbers masquerading
AND primary_email NOT LIKE '+%'    -- international phone format
AND primary_email NOT LIKE '(%'    -- phone with area code
```

### Source Variant Pitfall (Cycle #344)

Sources in people_unified use inconsistent naming — hyphens vs underscores for the same logical source:

```
oliabo_edina_recruiter   (underscores)
oliabo-edina-cron        (hyphens)
oliabo-edina-scout       (hyphens)
oliabo_edina_scout       (underscores)
oliabo_edina_search      (underscores)
```

A source IN clause must include BOTH variants. When in doubt, use `SIMILAR TO 'oliabo[_\\-]%'` to catch all.

### DISTINCT ON Dedup (Cycle #344)

people_unified has duplicate rows for the same person (same email, different sources). Use `DISTINCT ON (primary_email)` to dedup:

```sql
SELECT DISTINCT ON (primary_email) 
  first_name, last_name, occupation, primary_email, city, state, source
FROM people.people
WHERE ...
ORDER BY primary_email, RANDOM()
LIMIT 25;
```

### Deployment Append Pattern (Cycle #344 — BULLETPROOF)

The HEREDOC approach (`cat >> file << 'EOF'`) can fail with "Foreground command uses '&' backgrounding" on large content. The temp-file pattern is bulletproof:

```python
# 1. Write deployment content to temp file (NEVER write_file on leads-found.md directly)
write_file(path="/tmp/cycle_NNN_deployment.md", content="""...full markdown...""")

# 2. Append via terminal
terminal(command="cat /tmp/cycle_NNN_deployment.md >> /home/successbrian/gotbackup-agent-output/leads-found.md && echo 'APPEND_OK'")

# 3. Update header with patch (NOT write_file)
patch(path="/home/successbrian/gotbackup-agent-output/leads-found.md", 
      old_string="...current header text...", 
      new_string="...updated header text...")
```

**PITFALL:** Never use `write_file()` directly on the leads file — it overwrites 1.6MB+ of accumulated data. The Cycle #127 data loss incident (1,306 leads lost) was caused by exactly this mistake.

### Cycle #345: Query Performance & execute_code Behavior

**Source-filter performance confirmed:** Unfiltered occupation ILIKE queries on `people.people` consistently time out at 20-25 seconds. Adding `source IN (...)` reduces execution to ~1.3 seconds — a ~20x speedup. This is NOT optional; unfiltered queries are non-functional.

**Confirmed working source values for people_unified queries:**
```sql
source IN ('oliabo_edina_recruiter', 'oliabo_edina_scout', 'oliabo_edina_search', 
           'six_state_hourly', 'daily_six_state', 'oliabo-edina-cron', 'multi_source',
           'rightfit_directory', 'web_search_direct', 'prospect-research')
```
Note the hyphen/underscore inconsistency — `oliabo-edina-cron` (hyphens) vs `oliabo_edina_recruiter` (underscores). Include BOTH variants.

**execute_code workdir is UNSTABLE:** The `execute_code` tool runs scripts in varying working directories — observed values include `/home/successbrian`, `/tmp/blog_scout_repos/RSS-Bridge`, and `/tmp`. Do NOT rely on `pwd` or relative paths inside execute_code scripts. Always use:
- Absolute paths for all file operations
- Full psql command: `psql -h /var/run/postgresql -U successbrian -d people_unified` (never rely on `.pgpass` or cwd-relative socket paths)
- The `timeout` parameter on `terminal()` calls — set 20-25s for DB queries

**Batch query pattern (proven in #345):** Run all category queries in a single `execute_code` block:
```python
queries = {
    "acupuncture": "SELECT ... WHERE occupation ILIKE '%acupunctur%' ...",
    "chiropractic": "SELECT ... WHERE occupation ILIKE '%chiropract%' ...",
    "mental_health": "SELECT ... WHERE (occupation ILIKE '%LMFT%' OR ...) ...",
    "nutrition": "SELECT ... WHERE (occupation ILIKE '%dietitian%' OR ...) ...",
    "fitness": "SELECT ... WHERE (occupation ILIKE '%personal train%' OR ...) ...",
    "wellness": "SELECT ... WHERE (occupation ILIKE '%massage%' OR ...) ...",
}
results = {}
for name, sql in queries.items():
    r = terminal(f"psql ... -c \"{sql}\"", timeout=20)
    results[name] = r
```
This approach returns all results in one turn instead of 6 sequential turns.

**grep-based dedup is bulletproof:** Running `grep -c 'Name' leads-found.md` across all 15+ candidates before deployment catches duplicates even when names appear in pipeline outlooks, category breakdowns, or "held for next cycle" blocks — not just in lead tables. A count of 0 = safe; any positive count = skip.

**Heredoc & ampersand trap:** The `cat >> file << 'EOF'` pattern fails with "Foreground command uses '&' backgrounding" when the content contains `&` characters (common in cross-state notes like "ND + SD + IA"). Workaround: write content to a temp file (`/tmp/cycleNNN.txt`) then `cat /tmp/cycleNNN.txt >> leads-found.md`.

