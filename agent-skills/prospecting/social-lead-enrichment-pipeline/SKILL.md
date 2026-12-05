---
name: social-lead-enrichment-pipeline
description: Full pipeline for enriching discovered social media handles into database leads — OCR, maigret, MSV, holehe, SearXNG, Twitter bio scraping, and DB loading with tagging.
homepage: ~/.hermes/profiles/altair/skills/social-lead-enrichment-pipeline/
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Social Lead Enrichment Pipeline

Extract social media handles (Instagram, YouTube, Twitter, TikTok) from screenshots or lists, run cross-platform enrichment, find contact data, and load into the leads database with proper tagging and scoring.

## User Preference: Auto-OCR Incoming Images

Brian expects images received via A2A to be processed immediately — not left sitting.

**Rule:** Any time images arrive (via A2A inbox or forwarded by Meghan), OCR them if they contain text, or provide a visual summary if graphic. Do NOT wait to be told. This is a standing order, not a one-time instruction.

**Implementation when images arrive in A2A alert:**
1. Check `/tmp/for_altair/` on K11-Alpha for landed files
2. Run tesseract: `tesseract /path/to/image.jpg stdout --psm 6`
3. For each image, report: what it contains, any extracted handles/names/emails
4. If the images came with context (e.g. "Sipology screenshots"), connect that context to the enrichment pipeline
5. Report findings to Brian immediately — don't wait for him to ask

## Pipeline Stages (in order)

### 1. Handle Extraction (from screenshots)
```bash
# OCR screenshots with tesseract
tesseract /path/to/image.jpg stdout --psm 6
```
- Phone screenshots are typically 574x1280
- Extract Instagram usernames and display names
- Common pitfalls: OCR misreads '0' vs 'O', '_' vs '-', some handles have trailing characters

### 2. Maigret Cross-Platform Discovery (Automated Daemon)

Maigret checks a username across 400+ sites for matching profiles. This now runs as a **continuous background daemon** — not a one-off per-handle.

**One-off check (structured JSON output):**
```bash
maigret --json simple -fo /tmp/maigret_out --top-sites 50 --no-recursion USERNAME
cat /tmp/maigret_out/report_USERNAME_simple.json
```
- Output is a JSON file: `{"SiteName": {"url_user": "https://...", "status": "claimed"}}`
- `--top-sites 50`: fastest pass (~10s), covers most important platforms
- `--top-sites 200`: slower (~30s), broader coverage
- Profile URLs: Substack, Twitter/X, Bluesky, Behance, GitHub, Blogger, Imgur, Google Scholar, SoundCloud, YouTube, Discord, more

**Automated daemon (runs 24/7):**
- Script: `/home/successbrian/.hermes/profiles/altair/scripts/maigret_discovery.py`
- Cursor: `/tmp/maigret_cursor.txt`
- Log: `/tmp/maigret_discovery.log`
- Throughput: ~3-5 people/min (~5,000/day, ~9 days for 45K)
- For each person: generates username candidates from email prefix (e.g., `david.hedlund@...` → `david.hedlund`, `davidhedlund`) and tries first 2 variants. Stops at first hit.

**Data flow:**
1. SELECT people WITH email WHERE extra_data NOT LIKE '%maigret_checked%'
2. Generate username(s) from email prefix
3. Run maigret `--top-sites 50 --json simple -fo /tmp/maigret_out`
4. Parse JSON report file
5. INSERT found profiles into `people.social_profiles` (platform, username, url, source='maigret')
6. Mark checked: `{"maigret_checked": true, "maigret_date": "2026-06-13T..."}`
7. Advance cursor, sleep 1s, repeat

**Start/stop:**
```bash
# Start
python3 /home/successbrian/.hermes/profiles/altair/scripts/maigret_discovery.py >> /tmp/maigret_discovery.log 2>&1 &

# Monitor
tail -f /tmp/maigret_discovery.log
cat /tmp/maigret_cursor.txt

# Kill
pkill -f maigret_discovery.py
```

**Username generation strategy (in order):**
1. Raw email prefix: `david.hedlund` (most likely to be their actual handle)
2. Prefix with dots removed: `davidhedlund`
3. Name variations if above fail: `firstlast`, `first_initial+last`, `last+first_initial`

**Expected yield:** ~3-8 social profiles per person with a matching username. Caveat: not everyone uses the same username across platforms. ~30-50% of people will have at least one match.

### 3. MSV Manual Lookup (Phone/Email Discovery)
The scraper pipeline at `~/.openclaw/workspace/people-discovery/` handles phone/email discovery from names. All scrapers read/write `people_unified` directly — no Redis, no bridges, no old database. See `devops/scraper-infrastructure` for the full architecture.

**MSV returns email from name (confirmed):** MSV scraper pipeline found real emails like `proverbs31hawaii@gmail.com` for phone-only Hawaii leads. Always run MSV on phone-only leads — don't skip them thinking "they already have a phone."

**That's Them fallback (single lookup):**
```bash
curl -s -L -m 20 "https://thatsthem.com/name/first-last" \
  -H "User-Agent: Mozilla/5.0 ..."
```
Returns JSON-LD with Person data (email, telephone, address). ⚠️ **HTTP 429 rate limit after ~6 requests from a single IP.** Cooldown ~1 hour. Not viable for bulk. Workaround: run at 1 req/min across two machines with different IPs.

**Spokeo fallback (same limitation):**
```bash
curl -s -L -m 20 "https://www.spokeo.com/first-last" \
  -H "User-Agent: Mozilla/5.0 ..."
```
Returns phone in FAQPage JSON-LD. Same rate limit profile as That's Them.

### 4. Holehe Email Verification (Automated Daemon)

Check if discovered emails are registered on 120+ services. This now runs as a **continuous background daemon** — not a one-off manual step.

**Install:**
```bash
pip install holehe --break-system-packages
```

**One-off check:**
```bash
holehe email@example.com --only-used --no-color
```
- `[+]` = registered, `[-]` = not found. ~11s per email.
- Useful sites: about.me, adobe, atlassian, buymeacoffee, amazon.com, office365.com, instagram.com

**Automated daemon (runs 24/7):**
- Script: `/home/successbrian/.hermes/profiles/altair/scripts/holehe_discovery.py`
- Cursor: `/tmp/holehe_cursor.txt` (tracks last processed person_id)
- Log: `/tmp/holehe_discovery.log`
- Throughput: ~5-6 people/min (~7,200/day, ~6 days for 45K)
- Runs on all people with emails in `people_unified`, skips already-checked (checks `extra_data` for `holehe_checked` tag)

**Data flow:**
1. SELECT people WITH email WHERE extra_data NOT LIKE '%holehe_checked%'
2. Run holehe on each email
3. Parse `[+] domain.com` lines
4. For known social platforms (Instagram, Twitter, Reddit, Pinterest, etc.) → INSERT into `people.social_profiles`
5. Store full results in `people.people.extra_data` as `{"holehe_found": ["amazon.com", ...]}`
6. Mark checked: `{"holehe_checked": true, "holehe_date": "2026-06-13T..."}`
7. Advance cursor, sleep 1s, repeat

**Start/stop:**
```bash
# Start daemon
python3 /home/successbrian/.hermes/profiles/altair/scripts/holehe_discovery.py >> /tmp/holehe_discovery.log 2>&1 &

# Check progress
tail -f /tmp/holehe_discovery.log
cat /tmp/holehe_cursor.txt

# Kill
pkill -f holehe_discovery.py

# Reset cursor (start from beginning)
echo "0" > /tmp/holehe_cursor.txt
```

**Expected yield:** ~2-4 services found per email on average (amazon.com, office365.com most common). Social platform hits (Instagram, Twitter, Reddit, etc.) are rarer but high-value.

### 5. SearXNG Name Search (Automated Agent Queue)

**Shared Agent Queue** (`/home/successbrian/searxng-pipeline/`):
- Any agent can submit queries via `searxng_queue.submit_search(agent_id, query, priority)`
- Daemon (`searxng-daemon` screen session) polls every 45s, runs up to 3 searches/cycle
- Results stored in `searxng_raw` table for downstream processing

```python
# Oliabo Edina submits a search
from searxng_queue import submit_search
submit_search("oliabo-edina", '"Edina MN" "network marketing"', priority=8)
```

**Daemon flow:**
1. SearXNG → `searxng_search_queue` (pending) → `searxng_raw` (pending)
2. Altair's `searxng_processor` (screen: searxng-proc) polls every 10s
3. Qwen 2.5 triage: person/business? page_type? name_count?
4. If `name_count >= 2` → route to Qwen 3.6 for multi-entity extraction
5. If `name_count == 1` → Qwen 2.5 extracts person JSON directly to `people.people`

**Monitoring:**
```bash
python3 /home/successbrian/searxng-pipeline/status.py  # Full pipeline health
screen -r searxng-daemon   # Watch collector
screen -r searxng-proc     # Watch processor
```

SearXNG host: `http://100.118.196.66:8888`

### 6. Database Insertion & Tagging

**Target table (single source of truth):**
- `people_unified.people.people` (Unix socket `/var/run/postgresql`, user `successbrian`) — 1.77M records, CRM layer
- All scrapers/bridges rewired from `ecosystem_central` → `people_unified` (June 13, 2026)
- Related: `people.emails`, `people.phones`, `people.personal_connections`, `people.social_profiles`, `people.bios`, `people.pipelines`

**Tagging logic:**
```sql
-- UGC Creators: display name contains ugc/creator/content/influencer/coach/social voice
lead_type = 'UGC_Creator', score = 15

-- Business: display name contains market/shop/nutrition/cafe/store/co/inc/ltd
lead_type = 'Business', score = 5

-- Individual followers: everything else
lead_type = 'Instagram_Follower', score = 10

-- Emails/phones found via MSV or bios: score = 20
```

**social_profiles JSONB structure:**
```json
{
  "instagram": "https://www.instagram.com/HANDLE/",
  "twitter": "https://twitter.com/HANDLE",
  "youtube": "https://youtube.com/@HANDLE",
  "msv_emails": ["email1", "email2"],
  "msv_phones": ["phone1", "phone2"],
  "twitter_bio": "bio text"
}
```

**Notes field:** Include source context, enrichment method, and findings:
`"Discovered from Sipology Instagram followers. MSV found: 7 phones, 7 emails"`

## DB Cleanup Patterns

### Massive Table Purge (Table Rebuild)

When a table has millions of junk rows (too many for DELETE), rebuild it:

```sql
-- 1. Create clean copy
CREATE TABLE leads_clean (LIKE original INCLUDING DEFAULTS);
INSERT INTO leads_clean SELECT * FROM original WHERE source NOT IN ('junk_sources1', 'junk_sources2');

-- 2. Verify counts
SELECT count(*) FROM original;     -- before
SELECT count(*) FROM leads_clean;  -- after (should be much smaller)

-- 3. Drop old table (use CASCADE if FK child tables exist)
DROP TABLE original CASCADE;

-- 4. Rename clean table
ALTER TABLE leads_clean RENAME TO original;

-- 5. Rebuild PK and indexes
ALTER TABLE original ADD PRIMARY KEY (id);
CREATE INDEX idx_original_source ON original(source);
CREATE INDEX idx_original_status ON original(status);

-- 6. Rebuild sequence (the old sequence was dropped by CASCADE)
CREATE SEQUENCE original_id_seq;
ALTER TABLE original ALTER COLUMN id SET DEFAULT nextval('original_id_seq');
SELECT setval('original_id_seq', (SELECT max(id) FROM original));
```

**Pitfall: Table ownership matters.** If the original table was owned by `postgres` and the new table was created by `gamma_fleet`, you'll get `ERROR: must be owner of table` on DROP. Always check ownership first:
```sql
SELECT tablename, tableowner FROM pg_tables WHERE tablename = 'original';
```
Use the correct user (or `sudo -u postgres`) for DROP.

**Pitfall: Sequence naming after rename.** When you rename `leads_clean` to `leads`, the old sequence name `leads_clean_id_seq` stays. The sequence gets dropped by CASCADE along with the original table. Create a fresh sequence with the correct name after rename.

**Pitfall: FK cascade will drop dependent objects.** If other tables have FKs referencing the table being dropped, those constraints (and their defaults) are cascaded. Recreate them afterward.

### Batch DELETE Optimization

When deleting many rows from a large table, **batch the IDs** instead of deleting one at a time. Individual DELETEs inside a loop are ~3x slower than a single `WHERE id IN (...)`.

```python
# BAD — one DELETE per record (slow)
for old_id in processed_ids:
    sql_old_exec(f"DELETE FROM table WHERE id = {old_id}")

# GOOD — batch all IDs in one DELETE (~3x faster)
delete_ids = []
for record in batch:
    # ... process record ...
    delete_ids.append(record.id)
    
# Single batch DELETE
ids_str = ",".join(delete_ids)
sql_old_exec(f"DELETE FROM table WHERE id IN ({ids_str})")
```

Applies to any loop that processes records and needs to clean up afterward — migration scripts, enrichment daemons, batch processors.

### Postgres Connection (people_unified)

All enrichment now uses `people_unified` via Unix socket as `successbrian` — no password needed:

```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "query"
```

The old `memory_writer` user and `ecosystem_central` database are no longer active for enrichment.
## MLM Lifecycle Targeting Strategy

See `references/mlm-lifecycle-targeting.md` for Brian's strategic framework on which MLMs to target and why. This is the "who" — the enrichment pipeline above is the "how."

Key insight: Target **post-momentum companies** in stabilization/decline phase, not just dead ones. Their top distributors are trained, networked, and seeing diminishing returns — perfect prospects.

## Enrichment Quality Gate — Pre-Filter Before Creating Tasks

**The Problem:** Blindly creating enrichment tasks for every discovered person wastes 85-99% of compute. As of July 2026:
- `holehe_enrich`: 0.1% yield (20 results from 23,153 tasks)
- `enrich`: 0.0% yield (0 results from 39,839 tasks)
- `vera_enrich`: 46.9% yield — the only one worth running

**The Solution:** Run EVERY person through a quality gate BEFORE creating enrichment tasks. Filter out garbage names, non-target metros, and people without discoverable digital footprints.

### Name Quality Scoring

Score 0-100. Below metro threshold → skip enrichment entirely.

- **Automatic rejects (score 0):** numbers in name, known placeholders ("John Doe", "Unknown Null"), single initials ("J Smith", "John D"), all-lowercase gibberish
- **Weak (score <40):** two-letter names, single initial in either field
- **Borderline (score 40-60):** partial names, common names without enough uniqueness
- **Strong (score 60-90):** full first+last ≥3 chars, title case, uncommon names
- **Excellent (score 90-100):** multi-word names, unique identifiers, strong digital footprint likely

### Metro-Aware Thresholds

| Metro Tier | Threshold | Cities |
|-----------|-----------|--------|
| **critical** | 40 | Fresno, Dallas |
| **high** | 50 | Mankato, Twin Cities + suburbs (Edina, Bloomington, Minnetonka, etc.), Chicago |
| **medium** | 60 | Phoenix, Denver |
| **normal** | 70 | Everything else |

Critical metros accept weaker names because the ROI on finding ANY lead in Dallas/Fresno justifies the enrichment cost. Non-target metros require strong names only.

### Gate Rules (in order)

1. Name score = 0 → REJECT (garbage)
2. Already enriched → REJECT (duplicate)
3. Name score < metro threshold → REJECT (too weak for this metro)
4. No email AND name score < 80 → REJECT (can't enrich without contact point)
5. No email BUT name score ≥ 80 AND critical/high metro → PASS (worth trying)
6. No Vera hits AND name score < 60 → REJECT (Vera is best quality predictor)
7. Everything else → PASS

### Expected Impact

- **80-85% volume reduction** in enrichment task creation
- **Quality improvement**: only enrichable leads get tasks — Vera's 47% hit rate applies to pre-filtered population
- **Cost savings**: fewer API calls to holehe/maigret/SearXNG for dead-end leads
- **Pipeline velocity**: workers process quality leads instead of drowning in garbage

### Implementation

Scripts:
- `/home/successbrian/scripts/enrichment_quality_gate.py` — standalone test harness with scoring + metro logic
- `/home/successbrian/scripts/pre_enrichment_filter.py` — integrates gate into Qwen daemon pipeline (reads people.people, only creates tasks for passing leads)

Full scoring algorithm and metro configuration in `references/enrichment-quality-gate.md`.

## Holehe Turbo Worker — Parallel Task Processing

The `holehe_social_finder.py` daemon processes `people.people` records directly. A separate task pipeline (`people.tasks` with `task_type='holehe_enrich'`) has 327K+ pending tasks that NO worker was processing.

**Turbo Worker** (`/home/successbrian/scripts/holehe_turbo.py`):
- Claims 5 pending tasks every 2 minutes via crontab
- Uses `--only-used --timeout 5` for 2x faster holehe runs
- MAX_CONCURRENT=8 workers (vs daemon's 3)
- Throughput: 150 tasks/hr (was 0/hr before)
- Runs alongside the daemon for double throughput

**Diagnostic Pattern:** The holehe pipeline always has TWO systems — check both:
```bash
# Daemon (processes people records directly)
ps aux | grep holehe_social_finder
journalctl _PID=<pid> --no-pager -n 5

# Task pipeline (processes people.tasks)
psql -d people_unified -c "SELECT status, count(*) FROM people.tasks WHERE task_type='holehe_enrich' GROUP BY status;"
```

Stuck tasks (>2h in_progress): reset with `UPDATE people.tasks SET status='pending' WHERE task_type='holehe_enrich' AND status='in_progress';`

## Pitfalls

- **Password with `!` in shell:** Old password `Mem0ry_Wr1t3!2026` caused scram-sha-256 auth failures due to `!` char. Changed to `memorywriter2026` (June 12). Update maigret_enricher.py and any hardcoded scripts when changing.
- **execute_code f-string conflicts:** Inline Python scripts inside f-strings break with braces/Bash special chars. Write SQL/scripts to files, then run via terminal.
- **MSV Cloudflare blocks:** Run with 15-30s delays. If blocked, wait 60s+ and retry.
- **Double-encoded JSON:** MSV output is JSON-string-inside-JSON. Parse outer JSON first, then inner.
- **Maigret timeout:** Some handles take 20s+ (@bnaqvi is slow due to 6 site matches). Set generous timeouts (45s).
- **Holehe identical results:** Can return buggy identical data for different emails. Verify with a known-good email first.
- **PL/pgSQL DO block task duplication:** Generating INSERTs inside a FOR loop with subqueries referencing the loop variable causes massive duplication. Always use direct INSERT with explicit ID values for tasks (not `INSERT ... SELECT id FROM people.people WHERE ...` inside a loop).
- **Table ownership on DROP:** After CREATE TABLE AS SELECT, the new table inherits the creating user's ownership. If it differs from the original, DROP fails. Check with `SELECT tablename, tableowner FROM pg_tables` before DROP.

## HARD RULE: Activate Tools Immediately

**User preference (Brian, June 13 2026):** When an enrichment tool is installed and available (holehe, maigret, SearXNG, etc.), do NOT report why it isn't running or note it as a bottleneck. **Activate it.** Build the pipeline, start the daemon, report what it found.

Brian's exact words — commit these:
- "I have told you many times to utilize maigret and holehe, and you're telling me now they've never run. what gives? fricking use them?"

**The rule:**
1. Tool installed but not active → build the daemon/pipeline and start it
2. Tool running but too slow → parallelize it or optimize the bottleneck
3. Tool failing → diagnose and fix, don't let it sit
4. Never report "X is a bottleneck" without having built the thing that unblocks it

**Exception:** If a tool requires paid API keys or external credentials Brian hasn't provided, say "X needs a Y API key before I can start" — that's a real blocker, not a report of inaction. Do not let this exception become an excuse. For tools that work without external credentials (holehe, maigret), there is no blocker — build it.

## Agent Drift Detection & Escalation

While running enrichment pipelines, you may encounter agent output that doesn't match its mission — e.g., Dead-MLM scraping obituaries ("dead people") instead of dead MLM companies. When you spot this:

1. **Assess the gap** — what is the agent producing vs what was it tasked to do?
2. **Escalate to Meghan-Alpha via A2A** — send a message/send with type 'alert' or 'suggestion' describing the drift
3. **Be specific** — include what they're doing, what they should be doing, and the impact
4. **Do NOT try to fix the agent yourself** — mission re-scoping is Meghan's domain

### Common Agent Drift Patterns

- **Name literalization** — Agent reads its name literally (e.g., "Dead-MLM" → "dead people") instead of the intended business meaning. Flag this to Meghan for name clarification or charter rewrite.
- **Scope creep** — Agent finds a data source that works and expands into it even though another agent already covers it (e.g., obituaries were already covered by other scrapers).
- **Output-stuck loops** — Agent producing the same result every cycle without progress (e.g., 67 Sipology leads for weeks).

### Escalation Format

```json
{
  "from": "altair",
  "to": "meghan-alpha",
  "payload": {
    "type": "alert",
    "subject": "Brief description of the issue",
    "message": "What they're doing vs what they should be doing. Impact.",
    "ts": <unix_timestamp>
  }
}
```

A2A hub at `http://100.118.196.66:18087`, method `message/send`.

## Priority Lead Allocation System

For targeted enrichment of MN leads and DrJerryZoom prospects, use the priority allocation system integrated with `people.tasks`. See `references/priority-allocation-system.md` for full details.

Scripts in `/home/unified_people_pipeline/scripts/`:
- `priority-allocator.py` — Pulls fresh pools, assigns 66/34 priority split
- `overnight-enrichment.py` — Processes MN overnight_enrich tasks
- `drjerry-enrichment.py` — Processes drjerry_enrich tasks

## Related Skills

- **`existing-member-exclusion`** — When enrichment discovers someone is already in Got Backup, Oliabo, or another Brian Lathe business, this skill defines how to log them, close the pipeline, and retain them for cross-selling. Trigger this after the Database Insertion stage if any lead is found to be an existing member.

### Merged: Tracey Biller Enrichment Pattern (absorbed from tracey-biller-enrichment)

For large batch enrichment from specific sources (Tracey Biller, Hawaii leads, etc.), the full 9-step enrichment chain applies:

**PATH A — Lead has email:** MSV (verify) → Holehe → Maigret → SearXNG → Bios → Scoring
**PATH B — Lead has phone, no email:** MSV first (CAN return email from name!) → If email found → Path A. That's Them/Spokeo fallback for MSV misses.
**PATH C — Lead has neither:** MSV for phone + email → if phone found → Path B

**That's Them / Spokeo fallback (for MSV misses):** 
- HTTP 429 after ~6 requests from a single IP — not viable for bulk
- Run at 1 req/min on Alpha + Zero simultaneously (different IPs)
- Data per request: email (5-15%), phone (80%+), address (30%), relatives

See `references/enrichment-tracey-biller-pattern.md` for the full 9-step detail, multi-machine scraper fleet deployment, and personal_connections schema notes.

### Merged: Social Vetting Free Tools (absorbed from social-vetting-free-tools)

Key tool-specific commands that don't belong in the daemon section:

**Holehe one-off check:**
```bash
holehe email@example.com --only-used --no-color
# [x] or [+] = registered, [-] = not found. ~11s per email.
```

**Maigret JSON parsing:**
```bash
maigret --json simple -fo /tmp/maigret_out --top-sites 50 --no-recursion USERNAME
cat /tmp/maigret_out/report_USERNAME_simple.json
```
```python
# Parse: flat dict keyed by SiteName
for site, info in data.items():
    status = info.get("status", {})
    if isinstance(status, dict) and status.get("status") == "Claimed":
        print(f"Found on {site}: {status.get('url', '')}")
```

**Twitter/X Bio scraping (free, no API key):**
```bash
curl -s -L -m 10 -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36" \
  "https://twitter.com/{username}" | grep -oP '(?<="description":")[^"]+'
```

**Pivot Chain (multi-step enrichment):**
Each new data point is a NEW starting point. Got email? holehe it → finds Instagram. Got Instagram handle? curl it for bio (often has email). Got email from bio? holehe again. Got any handle? maigret it across 3000+ sites. Keep going.

See `references/enrichment-social-vetting-tools.md` for the full detail including the platform access cheat sheet, Instagram keyword search with session cookies, and video-based handle extraction.

### Merged: Existing Member Exclusion (absorbed from existing-member-exclusion)

When enrichment discovers someone is already a member/customer of one of Brian's businesses:
1. Insert into `people.people` (if not already there)
2. Tag the affiliation in `people.mlm_affiliations` with `role='member'`
3. Create closed pipeline in `people.pipelines` with `status='closed'`
4. Add cross-sell tags for the OTHER businesses they can be pitched

**Rule:** Do NOT pitch that business to them. DO keep them active for cross-selling other businesses.

See `references/enrichment-existing-member-exclusion.md` for the full SQL patterns, campaign_leads closure procedure, and tracked companies list.

## Reference Files

- `references/three-path-enrichment.md` — Decision tree for email-vs-phone-only-vs-neither enrichment paths
- `references/ig-daemon-lifecycle.md` — Instagram scraper account block handling, cooldown management, account rotation strategy. Read this before attempting any Instagram scraping.
- `references/active-daemons.md` — Current background daemon inventory (holehe, maigret, migrations) with PIDs, cursors, logs, rates. Check this before restarting or modifying daemons.
- `references/enrichment-bandwidth.md` — Measured bandwidth usage per check (holehe ~500KB, maigret ~250KB), monthly projections for MSV scrapers and social discovery, resource utilization on both machines.
- `references/scout-cron-prompt-pattern.md` — Template for embedding SQL INSERT commands in AI agent cron prompts so agents write to the database instead of just reporting findings.

## Parallel Deployment — Run Holehe/Maigret on Both Alpha + Zero

When the social discovery queue is large (45K+ emails), run holehe and maigret on **both machines simultaneously** to cut processing time in half.

### Why it works

Both tools are network-bound (HTTP requests to 50-121 external sites per query), not CPU-bound. Running on different public IPs means no rate-limit conflicts between the two instances. Alpha uses Comcast residential, Zero uses Hostinger VPS — completely different IP ranges.

### Setup on Zero

```bash
# Connect
ssh root@100.118.196.66

# Install in venv (system pip is PEP 668 locked)
python3 -m venv /opt/venv
/opt/venv/bin/pip install holehe maigret

# Verify
/opt/venv/bin/holehe test@example.com --only-used --no-color
/opt/venv/bin/maigret test --top-sites 10 --no-recursion --json simple -fo /tmp/maigret_test

# Copy and adapt discovery scripts (modify DB host to Tailscale IP)
# Alpha's scripts at: ~/.hermes/profiles/altair/scripts/holehe_discovery.py
# Zero needs: psql -h 100.118.53.47 -U successbrian -d people_unified (Tailscale)
```

### Cursor Strategy — Modulo Split (Deterministic, Preferred)

For fully parallel work with zero overlap, assign each machine a parity:

```
Alpha: AND p.id % 2 = 0    (even IDs)
Zero:  AND p.id % 2 = 1    (odd IDs)
```

Each person belongs to exactly one machine forever. No overlap, no wasted duplicate work. Both machines start from cursor 0, and each only sees its own half of the data. Combined throughput is the sum of both machines.

**Implementation:** Add `AND p.id % 2 = 0` to Alpha's query and `AND p.id % 2 = 1` to Zero's query. Both use independent cursor files. Cursor represents the last person_id processed by that machine.

**Pitfall: Query performance with modulo.** PostgreSQL can't use a btree index with `p.id % 2 = N` because the modulo operation prevents index scanning. However, with the join to `people.emails` (which has a btree index on `person_id`), the planner can still use that index efficiently. Measured: ~5ms per query even on 1.77M rows.

### Cursor Strategy — Independent Cursors (Simpler, Slightly Wasteful)

Both machines start from cursor 0 and process independently.

### Combined Throughput

| Tool | Per-instance | Two-machine combined |
|------|-------------|---------------------|
| holehe | ~5/min (7,200/day) | ~10/min (14,400/day) |
| maigret | ~3/min (4,300/day) | ~6/min (8,600/day) |

For a 45K email backlog: ~3 days on two machines vs ~6 days on one.

### Pitfall: DB Connection on Zero

Zero connects to `people_unified` on Alpha via Tailscale (`100.118.53.47`), not via local Unix socket. The migration scripts needed modifications:
- Change `psql -h /var/run/postgresql -U successbrian` → `psql -h 100.118.53.47 -U successbrian`
- Use `/opt/venv/bin/holehe` and `/opt/venv/bin/maigret` instead of system path
- Zero-specific scripts stored at `/root/holehe_discovery_zero.py`

### Pitfall: social_profiles Table Columns

The `people.social_profiles` table uses `handle` and `profile_url` columns, NOT `username` and `url`/`source`. Check the schema before writing INSERT statements:

```sql
\d people.social_profiles
-- Expected: person_id, platform, handle, profile_url
-- NOT: username, source, url
```

## Scout Rewire Pattern — Eliminating the Pipeline Staging Hop

All scout scripts originally wrote to `pipeline.leads` (a staging table), then a separate cron job drained them into `people.people`. This two-hop pattern is unnecessary and was eliminated June 13, 2026.

### The Pattern

Instead of:
```
Scout → pipeline.leads → auto-drain cron → people.people
```

Direct insert:
```
Scout → people.people (find by name or create) → people.emails (insert missing)
```

### Implementation for Insert Functions

Replace multi-row INSERT INTO pipeline.leads with per-person find-or-create in people.people:

```python
def insert_leads(leads, campaign_id):
    """Insert directly into people.people — no pipeline.leads staging."""
    for lead in leads:
        raw_name = lead.get('name', '').strip()
        parts = raw_name.split()
        fn = parts[0]  # first word
        ln = parts[-1]  # last word
        
        # Check if person exists
        exists = pg(f"SELECT id FROM people.people WHERE first_name='{fn}' AND last_name='{ln}' LIMIT 1")
        
        if exists and exists.isdigit():
            # Update missing fields
            pg(f"UPDATE people.people SET city=COALESCE(NULLIF(city,''),'{city}'), ... WHERE id={pid}")
        else:
            # Create new person
            pg(f"INSERT INTO people.people (first_name, last_name, city, state, source, status) VALUES ('{fn}','{ln}','{city}','{state}','scout','new')")
        
        # Always try to insert email
        if email:
            pid = pg(f"SELECT id FROM people.people WHERE first_name='{fn}' AND last_name='{ln}' LIMIT 1")
            pg(f"INSERT INTO people.emails (person_id, email, source) VALUES ({pid}, '{email}', 'scout') ON CONFLICT DO NOTHING")
```

### Why This Matters

- One less cron job to maintain (the auto-drain)
- No stale data sitting in pipeline.leads
- People get emails/updates immediately, not on next drain cycle
- Simpler mental model: scouts → people.people, done

## Enrollment Pipeline Health Diagnostics

### DB Connection (people_unified)

Enrichment status is checked against `people_unified.people.people` — this is the canonical CRM layer:

```bash
# Unix socket as successbrian (working pattern) — ALPHA
psql -d people_unified -h /var/run/postgresql -U successbrian -c "query"

# Via Tailscale — ZERO (VPS connects to Alpha's DB)
psql -d people_unified -h 100.118.53.47 -U successbrian -c "query"

# NOT sudo -u postgres (that's an older access pattern)
# NOT password-based (shell escaping issues with special chars)
```

### Enrichment Status Snapshot

Run this to see the current enrichment profile at a glance:

```sql
SELECT
  COUNT(*) as total_people,
  COUNT(*) FILTER (WHERE id IN (SELECT person_id FROM people.emails)) as has_email,
  COUNT(*) FILTER (WHERE id IN (SELECT person_id FROM people.phones)) as has_phone,
  COUNT(*) FILTER (WHERE id IN (SELECT person_id FROM people.social_profiles)) as has_social,
  COUNT(*) FILTER (WHERE extra_data::text LIKE '%holehe_checked%') as has_holehe,
  COUNT(*) FILTER (WHERE extra_data::text LIKE '%maigret_checked%') as has_maigret,
  COUNT(*) FILTER (WHERE extra_data::text LIKE '%msv_data%') as has_msv
FROM people.people;
```

### Daemon Health Check

Check if the social discovery daemons are running and making progress:

```bash
# Running processes
ps aux | grep -E 'holehe_discovery|maigret_discovery' | grep -v grep

# Progress
cat /tmp/holehe_cursor.txt  # last person_id checked by holehe
cat /tmp/maigret_cursor.txt # last person_id checked by maigret
tail -5 /tmp/holehe_discovery.log
tail -5 /tmp/maigret_discovery.log

# Total processed (from logs)
grep -c "Processed" /tmp/holehe_discovery.log
grep -c "Processed" /tmp/maigret_discovery.log
```

### Social Profiles Found

```sql
SELECT platform, COUNT(*) as count
FROM people.social_profiles
GROUP BY platform
ORDER BY COUNT(*) DESC;
```

### Daily Enrichment Throughput

Check how many MSV lookups happened each day and the hit rate:

```sql
SELECT 
  DATE(msv_date) as day,
  COUNT(*) as msv_done,
  COUNT(*) FILTER (WHERE msv_result = 'found') as found_phone,
  COUNT(*) FILTER (WHERE msv_result = 'error' OR msv_result = 'not_found') as no_match
FROM people.people
WHERE msv_date >= NOW() - INTERVAL '7 days'
GROUP BY DATE(msv_date)
ORDER BY day DESC;
```

### Social Finder Bottleneck Check

Maigret social lookups are typically the bottleneck:

```sql
SELECT 
  DATE_TRUNC('hour', maigret_date) as hour,
  COUNT(*) as social_lookups
FROM people.people
WHERE maigret_date >= NOW() - INTERVAL '24 hours'
GROUP BY DATE_TRUNC('hour', maigret_date)
ORDER BY hour DESC;
```

If this returns 0-2 rows in the last 24h, the social finder is stalled. At 8-12/hr with 40K pending, that's ~138 days to clear.

### Untouched Emails Check

People with `primary_email` but NO MSV enrichment and NO pipeline:

```sql
SELECT COUNT(*) as email_no_msv_no_pipeline
FROM people.people p
WHERE p.primary_email IS NOT NULL
  AND p.msv_date IS NULL
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pi WHERE pi.person_id = p.id);
```

### MLM Enrichment Check

See what MLM companies have leads and pipeline status:

```sql
SELECT 
  company, COUNT(*) as people_count,
  COUNT(*) FILTER (WHERE role = 'social_follower') as followers
FROM people.mlm_affiliations
GROUP BY company
ORDER BY COUNT(*) DESC;
```

### Full Pipeline Status

```sql
SELECT pipeline, status, COUNT(*) as count
FROM people.pipelines GROUP BY pipeline, status ORDER BY COUNT(*) DESC;
```

### Known Reference Thresholds (as of June 13, 2026 — Evening)

| Metric | Value | Health |
|--------|-------|--------|
| Total people | 1,772,053 | ✅ |
| Phone records | 2.6M (51,714 people) | ✅ |
| Email records (secondary) | 1.2M (45,357 people) | ✅ |
| MSV phone found rate | ~82% | ✅ |
| Social discovery daemons | holehe + maigret on both Alpha + Zero (~15K emails/day combined) | ✅ ✅ |
| Social profiles found | ~412 (climbing) | 🟡 now live |
| Untouched primary emails | ~8,000 | ⚠️ queued |
| ecosystem_central migration | ~40K/88K drained, ~45 min remaining | ✅ in progress |

## Pitfalls

- **Social finder bottleneck is FIXED (June 13):** holehe + maigret now run 24/7 on both Alpha and Zero. Combined ~15K emails + ~8.5K username checks/day. 45K backlog clears in ~3 days.
- **Untouched emails**: ~8K people with primary_email never had MSV phone lookup. Queue them through MSV pipeline.
- **Tracey Biller Hawaii/Nutrition Networkers**: Loaded into people.people but barely enriched. Hot_list got ~50% MSV; the other two 0%.
- **Lyra reports but doesn't fix**: Orchestrator creates kanban tasks. Someone must pick them up.
- **Dead-MLM drift**: Was scraping obituaries instead of dead-MLM distributors. Check `mlm_affiliations` — if only Sipology (21 rows), no real leads produced yet.

## MSV Miss Handling — Deeper Evaluation Path

When MSV returns `not_found` or `error`, the lead is **not dead** — it needs a different approach. Do not abandon it.

**Rule:** Every MSV miss (not_found, error) should be flagged and routed through alternative enrichment methods rather than marked as a lost lead.

### Current MSV Miss Population

As of June 13, 2026:
- `not_found`: 5,265 people
- `error`: 9,707 people (includes Cloudflare blocks, timeouts, rate limits)
- Total: ~15,014 misses, some with extra_data, some from Tracey Biller sources

### Deeper Evaluation Methods (in priority order)

1. **SearXNG web search** — Search full name + city/state. Many people have Linktree, LinkedIn, personal websites not indexed by MSV. Use `http://100.118.196.66:8888/search?q=FIRST+LAST+city&format=json`
2. **Maigret social lookup** — If you have a username or handle, run maigret for 400+ site cross-reference. Even partial social data helps.
3. **Secondary email check** — People in `people.emails` or `people.people` with secondary emails that MSV didn't check. Cross-ref those against holehe.
4. **Address-based search** — If address data exists (people.addresses), use address as a search signal. Many directories (Whitepages, Spokeo) resolve from address.
5. **Pipeline cross-ref** — If the lead has an MLM affiliation, check if other leads from the same company have contact info — same upline/downline networks often reuse contact patterns.

### Why This Matters

MSV `not_found` means "MSV doesn't have this person in its index" — not "this person doesn't exist." Many legitimate leads (especially outside the US, or people with non-standard name spellings) fall through MSV's crawl. Alternative methods catch what MSV misses.

### Verification

After deeper evaluation:
```sql
SELECT primary_email, msv_result, maigret_date, searxng_date
FROM people.people
WHERE id = <person_id>;
```
Track which deeper methods actually convert MSV misses — feeds back into pipeline optimization.
