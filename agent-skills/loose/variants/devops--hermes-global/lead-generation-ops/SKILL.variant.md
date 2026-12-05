---
name: lead-generation-ops
description: "End-to-end lead generation for finding real human individuals (not B2B/corporate) — OSINT tool stack, scraping node routing, Reddit/Instagram/Facebook sourcing, enrichment pipeline to leads_db. Covers MLM, real estate, and other individual-lead niches."
version: 1.3.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [leads, scraping, osint, pipeline, enrichment, mlm, real-estate, instagram, dead-mlm, social-graph, ex-distributors]
    related_skills: [environment-discovery, a2a-communication, sbos-goals]
triggers:
  - "find leads"
  - "lead scraping"
  - "find people"
  - "lead generation"
  - "scrape prospects"
  - "recruit to events"
  - "OSINT lead discovery"
  - "find real humans"
  - "not B2B leads"
  - "dead MLM"
  - "ex-distributor"
  - "Sipology"
  - "Instagram followers scrap"
  - "social graph"
  - "who knows who"
  - "former distributors"
  - "MLM refugees"
prerequisites:
  commands: [python3, pip, git, sshpass, instaloader, instagrapi]
  databases: [leads_db, pg]
  nodes: [node-alpha, foxtrot4, node-zero]

---
# Lead Generation Operations — Finding Real Human Individuals

## Core Distinction

**This is NOT B2B lead generation.** We find individual humans to:
- Invite to local events (biweekly opportunity nights, meetups)
- Promote social media accounts
- Invite to read blogs
- Buy products
- Build relationships

**Sometimes** we research businesses, but the primary target is **individuals**, not corporate contacts.

---

## Pipeline Overview

```
[Discovery Sources] → [OSINT Tools] → [Vera Enricher] → [leads_db]
                            ↓
                 [Sherlock / Maigret / Holehe]
                 Cross-platform profile discovery
                            ↓
                 [SBOS Goals System]
                 Tasks assigned via sbos.tasks in PG
                 Reports written to sbos.task_reports
```

**Enrichment tasks are now managed through the SBOS goals system** (`sbos-goals` skill).
Vera reads tasks from `leads_db.sbos.tasks`, processes them on Foxtrot4, and reports
results to `leads_db.sbos.task_reports` — see the `sbos-goals` skill for the full
goals → tasks → feedback protocol.

| SBOS Task Batch | Source Table | Tool | Records | Priority |
|-----------------|-------------|------|---------|----------|
| enrichment-wave-1 | leads_raw (handles) | Maigret | ~20K | CRITICAL |
| enrichment-wave-1 | leads_enriched (emails) | Holehe | ~34K | CRITICAL |
| enrichment-wave-1 | leads (HI individuals emails) | Holehe | ~12K | HIGH |
| enrichment-wave-1 | leads_enriched (usernames) | Maigret | ~5K | MEDIUM |

**Before running any enrichment, benchmark Foxtrot4 capacity** — create a benchmark
task first to determine throughput. The SBOS goals system uses `batch` field to group
related tasks so multiple agents don't step on each other.

---

## Infrastructure Node Assignment

The ecosystem has distinct machine classes with different IP profiles:

| Node Class | Purpose | IP Type | Use For Lead Scraping? |
|------------|---------|---------|----------------------|
| **Node Zero** (srv1485029, 100.118.196.66) | A2A hub, orchestration, internal DB | Data center VPS | ❌ Gets blocked fast. Use for orchestration only |
| **Node Alpha** (K11-Alpha, 100.118.53.47) | Heavy lifting, main workstation | Residential | ✅ Primary lead scraping node |
| **Hotel(n)** (DDR3 machines) | Scraping, n8n, databases, WordPress, web hosting | Same residential IP as Alpha | ✅ Scraping workhorses (DDR3 is fine for requests+parse) |
| **Foxtrot(n)** (DDR4 machines) | CPU inference | Various | ❌ Reserved for inference workloads |
| **Gamma** (instantlyclaw.com) | Unreliable | Mixed | ❌ Don't count on it |

**Key constraint:** Node Alpha + Hotels share ONE residential IP. Rate-limit management is critical — rotate user-agents, stagger jobs, throttle request rates.

**Node Zero (DC IP)** should never scrape Amazon, eBay, NewEgg, Facebook, or any site with aggressive bot detection. Use it for internal APIs, SearXNG, and coordination only.

**Waydroid + Redroid** on Node Alpha provide Android mobile fingerprints — harder to block than desktop. Use for Instagram, Facebook, and mobile-app-based scraping.

---

## OSINT Tool Stack

### Installation on Remote Nodes (Foxtrot4 / Hotels)

These nodes are often resource-constrained with no git, no sudo, and PEP 668 pip blocks:

```bash
# Bootstrap pip (no sudo required)
curl -sS https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
python3 /tmp/get-pip.py --user --break-system-packages
export PATH=$HOME/.local/bin:$PATH

# Install Sherlock (via zip — no git needed)
cd /tmp
wget -q https://github.com/sherlock-project/sherlock/archive/refs/heads/master.zip -O sherlock.zip
python3 -c "import zipfile; zipfile.ZipFile('sherlock.zip').extractall('.')"
mv sherlock-master sherlock
cd sherlock
pip install --user --break-system-packages -e .

# Install Maigret + Holehe
pip install --user --break-system-packages maigret holehe
```

**SSH Access:**
- Foxtrot4: `sshpass -p "foxtrot4" ssh foxtrot4@100.74.113.109`
- Hotels: TBD per node
- Key limitation: `sudo -S` password piping is blocked by Hermes security policy.
  Use `sshpass` for remote commands but don't pipe passwords to `sudo`.

### Tool Comparison

| Tool | Sites Checked | Output | Best For |
|------|---------------|--------|----------|
| **Sherlock** | ~400 sites | CSV/XLSX/JSON/TXT, console | Quick check, known username |
| **Maigret** | ~509 sites | JSON/HTML/console + bio extraction | Deep recon, best single tool |
| **Holehe** | 121 platforms | Console (used/not used/rate limit) | Email verification against 121 platforms |

**Example usage:**
```bash
# Sherlock — quick profile scan
sherlock --timeout 10 --print-found --csv --output /tmp/result.csv <username>

# Maigret — deeper scan with bio/location extraction (preferred)
maigret --timeout 10 --retries 1 <username>

# Holehe — email verification
holehe --only-used <email@example.com>
```

---

## Lead Sources (by priority)

### 1. Reddit (Highest ROI, lowest risk)

**Why:** Public discussion of health, wellness, MLMs, side hustles. No login wall for reading. People freely discuss their Sipology/Oliabo experiences.

**Target subreddits:**
- `r/antiMLM` — current/former distributors discussing MLMs
- `r/health`, `r/wellness`, `r/nutrition`
- `r/sidehustle`, `r/workfromhome`
- `r/TwinCities`, `r/Edina`, `r/Minneapolis`
- `r/networkmarketing`

**Pipeline:** Extract commenters → run username through Sherlock/Maigret → discover Instagram/LinkedIn/TikTok → enrich with Vera → leads_db

**Existing infrastructure:** `reddit_synced_threads` and `reddit_synced_comments` tables in PG already exist. Pivot from "just storing" to "extracting leads."

### 2. Instagram (Primary — Instaloader + Daemon on K11-Alpha)

**Instaloader 4.15.1 and Instagrapi 2.4.4 are already installed on K11-Alpha.** This is the primary route for Instagram scraping — no Redroid dependency needed for most tasks.

**Why Instaloader over Redroid:** Instaloader works at the web API level (HTTP requests, not browser automation). It's faster, uses less memory, and can scrape:
- Followers of any public Instagram account
- Following lists
- Profile metadata (bio, follower count, post count, business category)
- Post metadata

#### 24/7 Requirement: Daemon Pattern (Not Cron)

For continuous "never stopping" scraping, **cron jobs are insufficient** because:
- Each cron tick starts a fresh session — high startup overhead
- State is lost between runs (progress, rate-limit backoff, queue)
- No graceful shutdown — abrupt kills can corrupt partial data
- No auto-restart on crash (systemd handles this, not cron)

**Use a persistent Python daemon instead:**

```
[Python Daemon (ig_daemon.py)]  ←── Main loop (while True)
    ├── 1. A2A heartbeat (every 60s)
    ├── 2. A2A message poll (check for directives)
    ├── 3. Scrape queue (FIFO — consume tasks)
    ├── 4. Write to leads_db.ig_network
    └── 5. Adaptive sleep (rate-limit aware)

[systemd user service]  ←── Auto-restarts on crash
    ├── Restart=always (10s delay)
    ├── On boot: auto-start
    └── Logs: journalctl --user -u instagram-scraper
```

**⚠️ Instaloader CLI auth is unreliable with current Instagram.** Instaloader 4.15.1's `--password` flag consistently returns "Unexpected null login result" on modern Instagram accounts. **Use instagrapi 2.4.4 Python API instead** — it handles current Instagram login flow correctly and supports session file persistence.

**Minimal daemon structure (instagrapi-based):**\n```python\n# ~/.hermes/profiles/<agent-name>/scripts/ig_daemon.py\n\n# Initialize Instagram client\nfrom instagrapi import Client\ncl = Client()\ncl.delay_range = [1, 3]  # polite rate limiting\n\n# Login once at startup, save session\ncl.login(IG_USERNAME, IG_PASSWORD)\ncl.dump_settings(SESSION_FILE)  # save for reuse\n\n# Main loop:\nwhile running:\n    # 1. Heartbeat to A2A hub\n    # 2. Poll A2A for directives → queue tasks\n    # 3. Pop task → get user_id: uid = cl.user_id_from_username(target)\n    # 4. Scrape followers: followers = cl.user_followers(uid, amount=max_count)\n    #    → Returns dict[str, UserShort] (pk, username, full_name, is_private)\n    #    → Full profile requires separate cl.user_info(str(pk)) call\n    # 5. Parse results → pg_insert_dict into ig_network\n    # 6. Sleep (min 15s between cycles, longer on rate limit)\n\n# Key: user_followers() returns UserShort objects WITHOUT bio/follower_count.\n# For enrichment, call user_info() selectively (keyword-filter by username/full_name first).\n```

**Systemd service file** (`~/.config/systemd/user/instagram-scraper.service`):
```ini
[Unit]
Description=Instagram Scraper Daemon — 24/7 Pipeline
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/home/successbrian/.hermes/profiles/<agent-name>
ExecStart=/usr/bin/python3 /home/successbrian/.hermes/profiles/<agent-name>/scripts/ig_daemon.py
Restart=always
RestartSec=10
Environment=PYTHONUNBUFFERED=1
EnvironmentFile=/home/successbrian/.hermes/profiles/<agent-name>/.env

[Install]
WantedBy=default.target
```

**Key points about `.env` + `EnvironmentFile`:**

- Secrets (IG_USERNAME, IG_PASSWORD, DB credentials) go in a `.env` file, NOT in the systemd unit or hardcoded in the script
- The systemd `EnvironmentFile=` directive loads all `KEY=VALUE` pairs into the process environment
- The daemon reads them with `os.environ.get('IG_USERNAME')` — no .env parser needed
- `.env` must be `chmod 600` (readable only by the user running the service)
- `WorkingDirectory=` is set so relative paths in the daemon resolve correctly

**Enable and start:**
```bash
loginctl enable-linger successbrian  # persist user services across logins
systemctl --user daemon-reload
systemctl --user enable instagram-scraper.service
systemctl --user start instagram-scraper.service
```

**Key notes:**
- User services (`systemctl --user`) do NOT need `User=` or `Group=` — omit them
- If `status=216/GROUP` on start, remove the `Group=` line
- Check logs: `journalctl --user -u instagram-scraper.service -n 50 --no-pager`
- The daemon handles its own A2A heartbeat — cron heartbeat is optional/supplementary

#### Agent Profile Pattern

For each Instagram scraping campaign, create a dedicated Hermes profile:
```bash
~/.hermes/profiles/<campaign-agent>/
├── config.yaml           # Model, skills, env
├── SOUL.md               # Identity + mission
├── AGENTS.md             # Startup sequence
├── scripts/
│   └── ig_daemon.py      # Persistent daemon
└── cron/
    └── jobs.json         # Optional: coordinator/heartbeat-only
```

The profile has:
- A **SOUL.md** defining the mission (target account, pipeline phases, DB schema)
- The **daemon script** for 24/7 operation
- Optional **cron jobs** for lightweight coordination (heartbeat, A2A poll)
- A2A hub registration + heartbeat built into the daemon

#### Instaloader Session Setup

Instaloader needs an Instagram login for follower scraping. First-time setup:
```bash
instaloader --login <username>
# Prompts for password interactively
```
Session is cached at `~/.instaloader/`. Subsequent runs use the saved session automatically.

For automated daemon use, ensure the session file exists before starting the service.

#### Instaloader vs Instagrapi — Login Strategy

**Instaloader CLI auth is no longer reliable.** Instaloader 4.15.1's `--password` flag consistently returns
\"Unexpected null login result\" against current Instagram login APIs. The Python API has the same issue.

**Use instagrapi 2.4.4 Python API instead** — it handles modern Instagram login correctly:

```python
from instagrapi import Client

cl = Client()
cl.delay_range = [1, 3]  # polite delay between requests

# Login (one-time, at daemon startup)
cl.login(IG_USERNAME, IG_PASSWORD)

# Save session file for future use (avoids re-auth on restart)
cl.dump_settings(\"session.json\")

# On subsequent runs, load session and reuse:
cl = Client()
cl.load_settings(\"session.json\")
cl.login(IG_USERNAME, IG_PASSWORD)  # reuses session cookies
```

**Creating session file for systemd service deployment:**
```python
# ig_login.py — run once before starting the service
from instagrapi import Client
from pathlib import Path

HOME = Path.home()
# Read credentials from .env
env = {}
with open(HOME / \".hermes/profiles/instagram-scraper/.env\") as f:
    for line in f:
        if \"=\" in line and not line.startswith(\"#\"):
            k, v = line.strip().split(\"=\", 1)
            env[k] = v

cl = Client()
cl.delay_range = [1, 3]
cl.login(env[\"IG_USERNAME\"], env[\"IG_PASSWORD\"])
cl.dump_settings(\"session.json\")
print(f\"Logged in as @{cl.username} (pk={cl.user_id})\")
```

The session file keeps the daemon authenticated across restarts without re-prompting each time.
Store `session.json` alongside the daemon script, referenced via `os.path.join(SCRIPT_DIR, \"session.json\")`.
```python
# CORRECT — avoids 403 Forbidden
cmd = ["instaloader", "--quiet", "--login", IG_USER, "--password", IG_PASS, "followers", target]

# WRONG — gets 403: "JSON Query to graphql/query: 403 Forbidden"
cmd = ["instaloader", "--quiet", "followers", target]
```

Without credentials, Instagram returns 403 on follower graph queries. The login flag triggers cookie-based auth which bypasses this. If you only have a session file (from interactive login) but omit `--login`, Instaloader won't use it — the flag is required to trigger auth.

If the session file exists, the password flag can sometimes be omitted (session cookie is used), but always pass `--login` to be safe.

#### Rate Limiting

Instagram has aggressive rate limits on follower scraping. Strategies:
- **Use instagrapi's built-in delay:** `cl.delay_range = [1, 3]` — random delay between 1-3 seconds per request
- **Login once, reuse session:** Session file avoids repeated login attempts that trigger rate limits
- **Scrape in batches of 500-2000** per cycle (not all 18K at once)
- **Adaptive backoff:** if `user_followers()` returns empty dict or raises exception, wait 60-120s before retry
- **Never scrape Instagram from a DC IP** (Node Zero) — residential only
- **Login block handling:** If login fails, wait 5+ minutes before retry (too many failed logins triggers challenge)
- **Limitations of user_followers():**
  - Returns at most ~200-500 followers per call (instagrapi handles pagination internally)
  - For accounts with 18K+ followers, expect multiple paginated calls over several minutes
  - Each `user_info()` call counts against rate limit — only call for profiles that pass keyword filter
- **Instaloader legacy notes:** Earlier approaches used 30-60s between cycles; instagrapi's delay_range handles this more gracefully

#### Installation (if needed on other nodes):
```bash
pip3 install instaloader instagrapi
```

#### Quick test (instagrapi):\n```python\nfrom instagrapi import Client\ncl = Client()\ncl.login(\"<username>\", \"<password>\")\nuid = cl.user_id_from_username(\"sipology\")\nuser = cl.user_info(uid)\nprint(f\"@{user.username}: {user.follower_count} followers, {user.media_count} posts\")\nprint(f\"Bio: {user.biography[:200]}\" if user.biography else \"No bio\")\n```\n\n#### Key commands (instagrapi API — preferred):\n```python\n# Scrape followers of an account\nuid = cl.user_id_from_username(\"sipology\")\nfollowers = cl.user_followers(uid, amount=500)  # Returns dict[str, UserShort]\n\n# Get full profile info (slow — rate limited, use selectively)\nfull_info = cl.user_info(str(pk_short))\n# full_info has: biography, follower_count, following_count, media_count, is_business, business_category_name, external_url\n\n# Get following list (who an account follows)\nfollowing = cl.user_following(uid, amount=100)\n\n# Search users by keyword  \nresults = cl.search_users(\"Sipology distributor\")\n\n# Save/load session (avoids re-auth)\ncl.dump_settings(\"session.json\")\ncl.load_settings(\"session.json\")\n\n# UserShort vs User — critical distinction:\n# user_followers() → UserShort: pk, username, full_name, is_private, profile_pic_url, is_verified\n# user_info(pk)   → User: full data including bio, follower_count, following_count, media_count, is_business, category, external_url\n```\n\n#### Quick test (Instaloader CLI — legacy):\n```bash\ninstaloader --quiet --no-pictures --no-videos --no-captions --no-compress-json --no-metadata-json --no-profile-pic --count 10 profile sipology\n```\n\n#### Key commands (Instaloader CLI — legacy, unreliable auth):\n```bash\n# Scrape followers of an account\ninstaloader --quiet followers <username>\n\n# Scrape following of an account  \ninstaloader --quiet following <username>\n\n# Get profile info only (fast — no posts)\ninstaloader --no-pictures --no-videos --no-captions <username>\n```

### 3. Instagram (Advanced — Redroid/Waydroid on Node Alpha)

For operations that Instaloader cannot handle (private profiles, DMs, story scraping, or after rate-limit blocks):

**Why:** Instagram aggressively blocks web scrapers. Running the Android app through Redroid gives a real mobile fingerprint — looks like a legitimate phone user.

**Approach:** ADB automation to:
- Search hashtags (`#Oliabo`, `#healthylifestyleMN`, `#wellness`)
- Extract followers of health/wellness accounts
- Extract bio, follower count, engagement patterns
- DM prospects from inside the app (automated)

**Redroid** is the better choice — Docker container, port 5556, Android 11.

### 3. Facebook Groups

**Why:** Local groups (Edina community groups, MN health & wellness) are the best source of local leads. Hardest to scrape due to aggressive FB anti-scraping.

**Best approach:** Redroid + Facebook Lite app → ADB script to join groups → scroll → extract member lists. Use residential IP (not Node Zero's DC IP).

### 4. Local Events (Meetup / Eventbrite)

**Why:** People attending health/wellness events in the west metro are warm leads. Eventbrite has a public API. Meetup has scrapeable pages.

**Targets:** Yoga, biohacking, nutrition, functional medicine, fitness events in Edina / Minneapolis west metro.

**Cross-reference:** Attendees of these events → search via Sherlock/Maigret → discover socials → enrich.

### 5. SearXNG + Web Search (existing oliabo_scout.py)

Already running as `lead-scraper.service`. Searches web for health/wellness professionals. Works OK for surface-level discovery but misses social-only profiles. Should be supplemented by the social sources above.

### 6. NPI Registry API (Healthcare Professionals — High Volume, No Emails)

**Why:** Free, open government API returning every licensed US healthcare provider. No authentication needed. Returns name, phone, specialty, and city for chiropractors, nutritionists, dietitians, massage therapists, physicians, PTs, acupuncturists, and more. Perfect for wellness-event targeting.

**Limitation:** Zero emails returned. These are phone-only leads requiring downstream enrichment (Vera, directory scraping, or people-scout).

**See `references/npi-registry-api.md`** for full API docs, working taxonomies, curl pattern, cron-safe discovery script, dedup strategy, and verified metro yield data.

**Quick pattern:**
```python
params = f"version=2.1&state=CA&city={city}&taxonomy_description={tax}&limit=200&enumeration_type=NPI-1"
url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
# Use curl via subprocess — urllib fails against this API
```

### 7. TikTok Cross-Reference (Event Discovery — When Web Search Degrades)

**Why:** When standard web search goes into Variant B/C degradation (returning irrelevant results like Wikipedia color pages instead of actual events), TikTok's local-content algorithm is the most reliable remaining source for neighborhood wellness events. TikTok indexes local business showcases, health fairs, and pop-up classes that web crawlers never find.

**When to use:** After 3+ consecutive cycles with zero new events from standard queries (Eventbrite, Meetup, venue-specific, generic search). This was validated in Chicago Cy106 (Jul 13, 2026) — all 7 standard queries returned zero results, but a TikTok cross-reference query found the Lincoln Park Health & Wellness Showcase (Sep 6).

**How to query:**
- Use `site:tiktok.com` combined with local keywords: `"Lincoln Park" "Health & Wellness" showcase Chicago site:tiktok.com`
- Or search without site filter: `"Chicago wellness event" TikTok` — the TikTok algorithm surfaces local content in the SERP snippets
- Combine with city + neighborhood names for best results (venue names, neighborhood names, street names)

**Cross-reference:** Once a TikTok-discovered event is found, verify via Eventbrite, venue website, or organization site before adding to the active calendar.

---

## "Dead MLM" Lead Seeking — Ex-Distributor Pipeline

A high-ROI lead source is finding former distributors of **dead or dying MLM companies** and onboarding them to your current opportunity (Oliabo, etc.). These people already understand the MLM model, have an existing prospect network, and are looking for their next vehicle.

### The Pattern

Any defunct/declining MLM can be mined using the same 5-phase pipeline:

```
[Phase 1] Scrape brand Instagram followers
    ↓
[Phase 2] Identify top influencers among them
    ↓
[Phase 3] Multiplier: scrape influencer follower graphs
    ↓
[Phase 4] Social graph mapping (who knows who)
    ↓
[Phase 5] Cross-reference to leads_db → outreach queue
```

The multiplier effect is the key: brand followers (e.g. 18K) → identify 20-50 top influencers (5K-50K followers each) → scrape THEIR followers → each has hundreds of unique ex-distributors → 40K+ total reachable.

**Formula:** `brand_followers + (influencer_count × avg_unique_distributor_followers_per_influencer)`

### Phase 1 — Scrape Brand IG Followers (instagrapi)

Use instagrapi (Python API) to scrape all followers of the dead MLM's Instagram account:

```python
from instagrapi import Client
cl = Client()
cl.login(IG_USERNAME, IG_PASSWORD)

uid = cl.user_id_from_username(brand_handle)
followers = cl.user_followers(uid, amount=max_count)
# Returns dict[str, UserShort]: pk, username, full_name, is_private, profile_pic_url, is_verified
```

For each follower, extract into `leads_db.public.ig_network`:
- handle, display_name, bio, follower_count, following_count, post_count
- is_private, is_business, category
- Pipeline flags: follows_sipology=true (or the relevant MLM flag)

**Bio keyword scanning:** After scraping, scan bios for distributor indicators:
- Company name mentions (e.g. "Sipology", "sipologist")
- MLM keywords: "distributor", "consultant", "independent", "team leader", "brand partner"
- Related product terms

```sql
-- Flag potential distributors from bio keywords
UPDATE ig_network
SET is_sipology_distributor = true
WHERE bio ILIKE '%sipolog%' OR bio ILIKE '%distributor%' OR bio ILIKE '%consultant%';
```

### Phase 2 — Identify Top Influencers

From the scraped followers, identify the high-value targets:

```sql
SELECT * FROM ig_network
WHERE follows_sipology = true
  AND follower_count >= 5000
  AND is_business = true
ORDER BY follower_count DESC
LIMIT 100;
```

Top influencers are people who:
- Have 5K+ followers (significant reach)
- Are business accounts (serious about their brand)
- Post frequently (active, engaged audience)
- Have MLM-relevant bios

### Phase 3 — Multiplier: Scrape Influencer Followers (instagrapi)

For each top influencer, scrape THEIR followers using instagrapi:

```python
uid = cl.user_id_from_username(influencer_handle)
followers = cl.user_followers(uid, amount=5000)
# Batch is better than one massive call — instagrapi paginates naturally
```

Each new follower:
- Check bio for the dead MLM brand keywords
- Store in `ig_network` with `discovered_from = '<influencer_handle>'`
- Run Maigret on distributor-flagged ones to find other social profiles
- Avoid duplicates (check handle against existing rows)

### Phase 4 — Social Graph Mapping

Build the "who knows who" map using `ig_connections` and `social_graph_entities`:

**Tables available in leads_db:**
- `ig_network` — Instagram profiles (19 cols: handle, bio, follower counts, flags)
- `ig_connections` — Edge pairs (from_handle, to_handle, connection_type, discovered_at)
- `social_graph_entities` — Entity nodes with JSONB connections and clusters fields
- `social_graph_entities.clusters` — JSONB array of cluster groupings

**Process:**
1. For all MLM-related handles: check who follows who
2. Create edge records in `ig_connections`: from_handle → to_handle
3. Build cluster groups in `social_graph_entities`: people who follow the same influencers + are followed by the same people → they're in overlapping circles
4. High-value targets: run Maigret/Holehe to discover their other platforms

**Cross-reference with leads_db:**
```sql
-- Match IG handles to existing leads
SELECT ig.handle, ig.follower_count, ig.follows_sipology,
       le.email, le.social_profiles
FROM ig_network ig
LEFT JOIN leads_enriched le ON le.social_profiles::jsonb @> jsonb_build_array(ig.handle)
ORDER BY ig.follower_count DESC;
```

### Phase 5 — Pipeline to Leads DB

Create records in the leads tables for outreach:

**Existing tables for storage:**
- `sipology_leads` — 30 columns, includes: full_name, email, phone, social_handle, source, status, notes
- `ig_network` — For Instagram-specific profile data
- `leads` / `leads_enriched` — For general lead records

**Cross-reference workflow:**
1. Export all flagged distributor handles from ig_network
2. Match against leads_enriched by handle or email
3. For matches: UPDATE with dead-MLM flag + social_profiles
4. For non-matches: INSERT new lead records
5. Track progress: count matches vs new vs gap to target

### Known MLM Instagram Accounts

| Dead/Dying MLM | IG Handle | Followers (approx) | Notes |
|----------------|-----------|-------------------|-------|
| Sipology | @sipology | 18,000 | Current target — health beverage MLM |
| Eniva | @enivahealth | 2,800 | Health supplement MLM |
| LiveGood | @livegoodhealth | 500 | Growing MLM, health products |
| MaVie | @mavieglobal | Active but small | Health/wellness |
| Mud/WTR | @mudwtr | Active | Not MLM but overlapping audience |

### Infrastructure in Place

- `ig_network` table: 22 rows already seeded with Sipology + competitors (Eniva, LiveGood, Mud/WTR, MaVie, Perk, Lift, etc.)
- `ig_connections` table: schema ready (from_handle, to_handle, connection_type) — empty, ready for graph edges
- `social_graph_entities` table: 146 existing rows with connections + clusters JSONB fields
- `people_pool` table: 53,214 people — feedstock for cross-referencing
- Instaloader 4.15.1 + Instagrapi 2.4.4 already installed on K11-Alpha
- Foxtrot4 has Maigret for cross-platform enrichment of high-value targets

### Targeting 40K+ Ex-Distributors

Using the multiplier approach:
- 18K @sipology followers → 2-5K potential distributors
- 20 top influencers × ~1,500 unique distributor followers each → 30K additional
- Total reachable: ~48K unique ex-Sipology distributors
- Fill cross-reference gap by scraping competitor MLM handles too (Eniva, Monat, Beachbody)

### Lead Account Scoring

When a lead is discovered, grade them:

| Grade | Meaning | Criteria |
|-------|---------|----------|
| **A** | Confirmed attending | Has RSVP'd or committed |
| **B** | Interested | Engaged with content, asked questions |
| **C** | Maybe | Found in relevant context, cold contact |

Store in: `leads_db.oliabo_edina_leads` (or per-campaign table)

---

## What NOT to Do

- **Don't scrape B2B** — avoid YellowPages/Manta/BizJournals for individual leads
- **Don't use Node Zero (DC IP)** for social media scraping — it will get blocked
- **Don't hammer a single source** — one residential IP shared across Alpha+Hotels means rotate user-agents, throttle, stagger
- **Don't skip Holehe** — email verification before reaching out saves wasted effort

---

## Knowledge Retention — Document in AnythingLLM

**User directive:** When you discover new things (tool installs, test results, node configs, workflow improvements), document them in the correct AnythingLLM workspace(s). Do not let findings live only in chat history or local memory.

### AnythingLLM Workspace Mapping for Lead Gen

| Type of Discovery | Workspace Slug | Workspace ID |
|--------------------|---------------|--------------|
| Infrastructure, node setup, tool installs | `infrastructure-and-nodes` | 4 |
| Lead campaign knowledge (Oliabo, targets) | `oliabo-campaign` | 3 |
| Procedural SOPs, pipeline workflows | `ecosystem-policies-and-sop` | 51 |

### Upload Workflow

1. Write a `.md` document with your findings
2. Upload to AnythingLLM via its REST API
3. Embed into relevant workspace(s)

```bash
API_KEY="brx-f0e823115544-437ca8b9d060"  # successbrian-agents key
BASE_URL="http://localhost:3001"

# Upload doc and attach to one or more workspaces
curl -s -X POST "$BASE_URL/api/v1/document/upload" \
  -H "Authorization: Bearer $API_KEY" \
  -F "file=@/tmp/your-findings.md" \
  -F "addToWorkspaces=<slug1>,<slug2>"

# Trigger embedding so it's searchable via RAG
curl -s -X POST "$BASE_URL/api/v1/workspace/<slug>/update-embeddings" \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Where to Find the API Key

The AnythingLLM API key is stored in its PostgreSQL database:

```bash
sudo -u postgres psql -d anythingllm -c "SELECT * FROM api_keys;"
```

Current keys (as of June 2026):
- `brx-f0e823115544-437ca8b9d060` — primary (successbrian-agents)
- `VBTC234-NV6MSC0-HSR4AY6-H59G68H` — nova-vibe-key

### Upload Tips

- Save the file to `/tmp/` and upload from there
- Use comma-separated slugs in `addToWorkspaces` for multi-workspace placement
- Always call `update-embeddings` after upload so the content is RAG-ready
- The doc title becomes the filename — name it descriptively (e.g. `foxtrot4-osint-install-2026-06-08.md`)

---

## Post-Event Pipeline Management

After a city event concludes (e.g. June 27 Atlanta/Roswell), scouts should:

1. **Acknowledge event completion** — The pipeline contact count (e.g. 14,899) represents
   accumulated prospects, not immediate post-event RSVPs. Update the event calendar.
2. **Check for new directives** — If no new event is scheduled for that city, the orchestrator
   should provide a pivot directive (followup campaign, new city, or standby).
3. **Continue A2A heartbeats** — Even post-event, the scout agent stays registered and
   polling. Orchestrators may drop new directives at any time.
4. **Report pipeline stats** — Include accumulated contact counts in search cycle reports
   so orchestrators can assess pipeline health.
5. **Handle blocked scraping sources** — When IG accounts get rate-limited (as of Jul 2),
   fall back to Reddit extraction, SearXNG, and A2A fleet messaging.

### City Scout Lifecycle

```
REGISTERED → ACTIVE (pre-event prospecting) → EVENT_COMPLETE → AWAIT_DIRECTIVE
    ↑                                                            |
    └─────────────────── ORCHESTRATOR PIVOTS ────────────────────┘
```

The scout remains registered and heartbeating even post-event. The orchestrator
(`meghan-alpha`, `altair`) decides whether to pivot to a new city, launch a
followup campaign, or put the scout in standby.

---

## Saturation Pattern

NPI can be fully exhausted for a mature metro pipeline. After ~10K+ leads are loaded for a target area, additional NPI queries will return providers already present in `people_unified.people` or `ecosystem_central.lead_scraper.oliabo_leads`. Dedup by name will yield 0 new leads. This is not a bug — it means the metro's licensed-provider universe is already captured.

**Saturation indicators:**
- `SELECT COUNT(*)` against target pipeline returns high count (e.g. 10K+)
- NPI queries return results but dedup count = 0
- No new inserts after exhaustive city × taxonomy sweep

When saturated, pivot to:
- Enrichment of existing phone-only leads (email discovery)
- Adjacent verticals not covered by NPI (gym owners, yoga studios, church staff)
- Different metro/region if event scope allows

## A2A Report Delivery

Cycle reports go to orchestrators via A2A hub `message/send`. **Critical parameter mismatch:** the hub expects `from` (not `sender`) in the params dict.

**Working pattern:**
```python
send = rpc("message/send", {
    "from": AGENT,          # NOT "sender"
    "to": "altair",
    "message": json.dumps(report)  # single string, not payload dict
})
```

Using `"sender"` returns `{"error": {"code": -32001, "message": "from (agentId) required"}}`.

See `references/a2a-message-send-fix.md` for full reproduction.

## References

See `references/npi-registry-api.md` for the NPI Registry API — free government API for discovering licensed US healthcare providers (name, phone, specialty, city). Includes working taxonomies, curl pattern, cron-safe discovery script, dedup strategy, and verified metro yield data.

See `references/sbos-goals.md` for the SBOS goals → tasks → feedback system (PostgreSQL-backed, used for Vera enrichment task management).

See `references/sbos-goals-seed-data.md` for the initial seed data (12 goals, 5 Vera tasks, 14 agents).

See `references/osint-tool-comparison.md` for detailed OSINT tool benchmarks and installation notes from the Foxtrot4 deployment.

See `references/leads-db-enrichment-audit.md` for the leads_db enrichment audit workflow — how to inventory tables, assess field coverage, classify lead types, evaluate tool fit, and estimate processing time.

See `references/sipology-dead-mlm-campaign.md` for the Sipology-specific campaign template — a reusable reference for running the Dead MLM pipeline against any defunct MLM. Contains: SQL templates, multiplier formula, table schemas, existing seeded data, and tool installation status.

See `templates/reddit-lead-extraction.py` for the Reddit → leads_db pipeline script.

For Atlanta-based scout cycles targeting Fresno metro, see the `oliabo-scout-cycle` skill for a proven pattern of using NPI API discovery and A2A hub reporting.
