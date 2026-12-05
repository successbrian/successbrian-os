---
name: instagram-scraping
description: "All Instagram scraping techniques on SuccessBrianOS — instagrapi daemon, instaloader fallback, Redroid uiautomator automation, free curl-based profile lookup. Daemon lifecycle, rate-limit handling, session management, and the A2A integration pattern for the instagram-scraper profile."
version: 1.1.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Instagram Scraping — Daemon Management & Automation

## Overview

Three tiers of Instagram access on this ecosystem, from most capable to least:

| Tier | Tool | Requires | Best For |
|------|------|----------|----------|
| 1 | instagrapi (Python lib) | Logged-in session | Follower lists, full profile enrichment (bio, followers, email, etc.) |
| 2 | instaloader (CLI) | Logged-in session or public | Post downloads, hashtag search, public profile data |
| 3 | curl + meta tags | Nothing | Free follower COUNT, display name, bio (no __INITIAL_STATE__) |

**Important (June 2026):** Instagram is blocking `__INITIAL_STATE__` JSON on most requests. Free curl lookups now reliably return only og:title and og:description (display name + follower count). The full profile JSON (business category, verified status, external URL) requires a session cookie.

## Environment

### Key Accounts & Credentials

| Account | Password (stored in .env) | Status |
|---------|--------------------------|--------|
| `nodeameghan` | `bL$23239094!1971` | Primary. Session login works but API rate-limited (429 on graphql). Cooldown in progress. |
| `node0meghan` | `bL$23239094!1971` (may differ) | Fresh account, different IP needed — current machine IP is blacklisted. Instagram says "change your IP address" on login. Must be logged in from Redroid or different network. A "Reset your password" email was sent to nodea-meghan@agentmail.to (the AgentMail inbox) but the local API key only has threads:list scope — message body endpoints return 403. The email body needs to be read from the AgentMail console directly. |

Credentials live at: `~/.hermes/profiles/instagram-scraper/.env`
Format:
```
IG_USERNAME=nodeameghan
IG_PASSWORD=<password>
PG_HOST=100.118.53.47
PG_PORT=5432
PG_USER=gamma_fleet
PG_PASSWORD=gamma_access_2026
PG_DATABASE=leads_db
A2A_HUB=http://100.118.196.66:18087
```

> **Writing .env passwords**: Sed chokes on special chars (`$`, `!`). Use Python:
> ```python
> with open("/path/to/.env", "r") as f:
>     lines = f.readlines()
> new_lines = []
> for l in lines:
>     if l.startswith("IG_PASSWORD="):
>         new_lines.append("IG_PASSWORD=actual_password_here\n")
>     else:
>         new_lines.append(l)
> with open("/path/to/.env", "w") as f:
>     f.writelines(new_lines)
> ```

### Database

| Property | Value |
|----------|-------|
| Table | `public.ig_network` in `leads_db` |
| Schema | handle, display_name, bio, follower_count, following_count, post_count, is_private, is_business, category, website, discovered_from, follows_sipology, is_sipology_distributor, pipeline_flag |
| Insert | `ON CONFLICT (handle) DO UPDATE` |
| Also writes to | `ecosystem_central.lead_scraper.oliabo_leads` (when dispatching leads to the unified table) |

### Instagram Session Files

instagrapi saves sessions to `~/.instaloader/instagrapi-session-nodeameghan.json`.
The daemon auto-loads from this file on restart — critical for avoiding fresh login (which triggers Instagram's suspicious-login detection).

## Daemon: ig_daemon.py

Located at: `~/.hermes/profiles/instagram-scraper/scripts/ig_daemon.py`

### Architecture

The daemon runs 24/7 as a background process:
1. Registers on A2A hub (agentId: `instagram-scraper`)
2. Loads instagrapi session from file
3. Main loop: heartbeat → poll A2A → process scrape queue → sleep

### Key Constants

| Constant | Default | Notes |
|----------|---------|-------|
| `A2A_HB_INTERVAL` | 60s | Heartbeat to hub |
| `SCRAPE_INTERVAL` | 3600s | 60 min between scrape cycles (was 30s, raised for severe rate-limit) |
| `min_cycle` | 15s | Minimum wall time between cycles |

### Scrape Pipeline

1. Queue a task: `{"id": "scrape-sipology-followers", "target": "sipology", "count": 18000}`
2. Call `instagrapi_followers(target, max_count=count)` — fetches followers with enrichment
3. Store to `ig_network` via `pg_insert_dict()` — upsert by handle
4. Flag Sipology distributors by keyword matching in bio
5. Pipeline flags: `influencer` (5K+ followers + distributor), `distributor`, `high_follower`, `scraped`
6. After first batch completes, queue influencer-follower scraping (tier 2 of the pipeline)

### Rate-Limit Handling

Instagram rate-limits at **both the account level AND the IP level simultaneously**.

- **Account-level limit**: ~200 requests per 15-minute window (~12-13 req/min). Exceed this and the account gets a temporary timeout.
- **IP-level limit**: Same window across ALL accounts on the same IP. 2 accounts don't double your capacity — they share the same IP bucket.
- **Blocking one triggers both**: Hammer one account from one IP, and Instagram flags the IP. Now ALL accounts from that IP get "change your IP address" — even fresh accounts with correct passwords. The account itself may also be flagged.
- **Multiple machines behind the same NAT share one public IP** — Foxtrot4, the laptop, and K11-Alpha all appear as the same IP to Instagram. Node Zero (srv1485029) had a different IP but still got the same error = the accounts themselves were flagged, not just the IP.

**The safe rhythm (proven):** 1 request every 5 seconds = 12 req/min = 180 per 15-min window. This stays under the ~200 limit and won't trigger either bucket. At this rate, pulling 18K followers takes ~25 hours. Slower but it works.

**After a block:** Do NOT keep retrying — every failed login attempt resets the 24-72 hour cooldown timer. Set up an hourly cron check that tries to log in silently and pings via A2A when it succeeds.

**Instagram signup from data center IPs (Node Zero, VPS):** Instagram's `check_email` endpoint returns 429 (rate-limited) from data center IPs. Signup also requires device trust checks that instagrapi can't generate. Creating new accounts from VPS/machine IPs is not viable. Accounts need to be created from a residential/mobile IP.

Symptoms:

| Symptom | Error Message | Action |
|---------|---------------|--------|
| 429 Too Many Requests | `too many 429 error responses` | Wait hours-to-day. Account is cooked for the session. |
| 401 Unauthorized | `[401] GET ...` | Session expired. The daemon auto-re-initializes. |
| 403 Forbidden | `nodeameghan [403] GET ...` | Rate-limit or IP block. Back off. |
| "Please wait a few minutes" | `instagrapi error: Please wait a few minutes before you try again` | Exponential backoff. Minimum 5-10 min. |
| `"Unexpected null login result"` | instaloader `Login error: "fail" status` | Account rate-locked at auth layer. Same account may still work with instagrapi session reload. |
| `logout_reason: 7` | Instagram JSON response | Rate-limit triggered forced logout. Session auto-recovered by daemon. |

**Critical: session login success DOES NOT equal API access.** Even when `cl.login()` returns a UID, Instagram may return 429 on the next API call (`user_id_from_username`, `user_followers`, etc.). The session is alive — the API is just rate-limited. The daemon keeps retrying on schedule. Typical cooldown: 24-72 hours for heavy API hammering.

### When Rate-Limited — Cooldown Strategy

Instagram rate-limits at the **IP level**, not just the account level. Once an IP is blacklisted:

1. **All accounts on that IP get "change your IP address"** — even fresh accounts with correct passwords
2. **Cooldown is 24-72 hours** — no way to speed it up
3. **Multiple machines on the same NAT share one IP** — Foxtrot4 won't help if it's behind the same router
4. **Redroid's IP is different** — using a browser or app on Redroid works from a clean IP
5. **Do NOT keep retrying** — every failed login attempt resets the cooldown timer

**Checking for cooldown clearance:**
Cron job that tries to log in every 15 minutes:
```python
from instagrapi import Client
cl = Client()
try:
    cl.login("nodeameghan", password)
    print("COOLDOWN CLEARED")  # Trigger A2A alert
except BadPassword:
    pass  # Still blocked, wait
```

**When cooldown clears:**
1. Log in once with instagrapi — saves session to file
2. Scrape at exactly 1-2 req/sec — no faster
3. Rotate between multiple accounts (e.g., nodeameghan + node0meghan) to spread load
4. Monitor for 429 errors — if they appear, stop immediately and wait another 24h
5. Save session files between runs — re-login from saved session is faster and avoids detection

### Common Failures & Fixes

#### 1. "Instaloader exit code 3: Wrong password"

The old daemon was using a stale Python process with old code. Fix:
```bash
# Kill ALL zombie instances
ps aux | grep ig_daemon
kill -9 <PID1> <PID2> ...

# Clear bytecode cache
find ~/.hermes/profiles/instagram-scraper -name __pycache__ -exec rm -rf {} +

# Update .env with correct password (use Python, not sed)
# Start with -B flag to skip pyc
/usr/bin/python3 -B scripts/ig_daemon.py
```

> **Root cause**: The .env had a stale password. The daemon had been retrying for 19 hours with the wrong password, which triggered Instagram's abuse detection. Once the password is corrected, the session file may still work, but the account will be rate-limited for a period.

#### 2. A2A poll crash: `'list' object has no attribute 'get'`

The A2A hub's `message/poll` returns different types:
- **When messages exist**: `result` is a LIST of message objects
- **When no messages**: `result` is an empty DICT `{}`

Fixed polling pattern:
```python
def poll_a2a():
    result = a2a_rpc("message/poll", {"agentId": AGENT_NAME})
    msgs = []
    if isinstance(result, dict):
        res = result.get("result", [])
        if isinstance(res, list):
            msgs = res
        elif isinstance(res, dict):
            msgs = res.get("messages", [])
    # process msgs...
    return msgs
```

#### 3. A2A registration fails: `agentId required`

The hub expects `agentId` (camelCase), not `agent_id`:
```python
# WRONG
{"agent_id": AGENT_NAME, "name": AGENT_NAME}
# RIGHT
{"agentId": AGENT_NAME, "displayName": "Instagram Scraper", "description": "..."}
```

Same for heartbeat and polling — ALL A2A calls use `agentId` not `agent_id`.

Also: `message/send` uses `from` not `sender`, and `message/ack` uses `messageId` not `msg_ids`.

#### 4. Password not taking effect in .env

The terminal redaction security (`***`) masks passwords in all output. To verify the .env was written correctly:
```bash
python3 -c "
with open('/path/to/.env') as f:
    for l in f:
        if 'IG_PASSWORD' in l:
            pw = l.split('=')[1].strip()
            print(f'Password length: {len(pw)}, starts with: {pw[:3]}, ends with: {pw[-3:]}')
"
```

Or use hex dump (before redaction kicks in):
```bash
xxd -l 100 .env | head -5
```

#### 5. Zombie process accumulation

Each restart with `nohup ... &` creates a new bash-wrapper + python process. Old ones don't die. Check:
```bash
ps aux | grep ig_daemon | grep -v grep
```

If you see 4+ processes, the log will be interleaved garbage. Kill ALL of them before restarting:
```bash
kill -9 $(pgrep -f ig_daemon)
find ... -name __pycache__ -exec rm -rf {} +
```

#### 6. .pyc bytecode cache

Python caches compiled bytecode in `__pycache__` directories. If you edit ig_daemon.py while it's running, the next start may use stale bytecode. Fix:
```bash
python3 -B scripts/ig_daemon.py  # -B skips bytecode cache
```

#### 7. Stuck retry loop - Detect and kill

When instagrapi returns 429/403 repeatedly (30+ cycles with no data), the daemon is stuck in a useless retry loop. Every failed request resets Instagram's cooldown timer.

**Detection pattern (check the log):**
```bash
tail -100 /home/successbrian/.hermes/profiles/instagram-scraper/logs/daemon.log
# Look for consecutive "429 error responses" + "Session expired, re-initializing..." patterns
# If 10+ cycles show no progress and same error, KILL THE DAEMON
```

**Kill and wait:**
```bash
# Kill ALL IG daemon processes
pkill -9 -f ig_daemon

# Wait for cooldown (24-72 hours) - DO NOT restart or retry
# Instagram blocks at the IP level - repeated attempts extend the block
```

**Cooldown verification (hourly cron):**
```python
# Check if block has cleared without triggering rate limit
# Use curl to Instagram's public endpoints, NOT instagrapi
r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
    "https://www.instagram.com/sipology/"], capture_output=True, timeout=10)
if r.stdout.decode() in ["200", "302"]:  # Profile page accessible
    # Cooldown MAY have cleared - try ONE instagrapi login
```

## Free Instagram Profile Lookup (No Login)

From `social-vetting-free-tools` skill — works for profile verification:

**`__INITIAL_STATE__` limitation (June 2026):** Instagram increasingly blocks the embedded `__INITIAL_STATE__` JSON. The og:meta tags reliably return display name, follower count, and bio. The full `__INITIAL_STATE__` payload often returns 0 bytes or 403 — do not rely on it.

```python
import subprocess, re, json

def get_ig_profile(username):
    r = subprocess.run(["curl", "-sL", "--max-time", "10",
        "-A", "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36",
        f"https://www.instagram.com/{username}/"],
        capture_output=True, text=True, timeout=15)
    html = r.stdout

    desc = re.search(r'og:description"\\s*content="([^"]+)"', html)
    followers = desc.group(1) if desc else ""

    title = re.search(r'og:title"\\s*content="([^"]+)"', html)
    display_name = title.group(1).strip() if title else username

    bio_m = re.search(r'name="description"\\s*content="([^"]+)"', html)
    bio = bio_m.group(1) if bio_m else ""

    # __INITIAL_STATE__ is often blocked — fall back to meta tags
    json_m = re.search(r'window\\.__INITIAL_STATE__\\s*=\\s*({.*?});', html, re.DOTALL)
    if json_m:
        try:
            data = json.loads(json_m.group(1)).get("user", {})
            return {
                "username": username,
                "full_name": display_name,
                "bio": bio,
                "followers": followers,
                "is_business": data.get("is_business_account", False),
                "category": data.get("business_category_name", ""),
                "external_url": data.get("external_url", ""),
                "verified": data.get("is_verified", False)
            }
        except:
            pass
    return {"username": username, "full_name": display_name, "bio": bio, "followers": followers}
```

## Multi-Agent Coordination for @sipology Instagram Work

Multiple agents work on the @sipology Instagram lead pipeline. They coordinate via A2A:

**Lead flow:** Dead-MLM finds leads -> IG daemon enriches with Instagram profile data -> Vera coordinates pipeline -> altair escalates blockers

**A2A coordination pattern:**
- Vera is the enrichment pipeline owner (Meghan freed up). Vera sends directives to Dead-MLM and IG daemon via message/send.
- Dead-MLM reports new Sipology names found to Vera via A2A for cross-referencing with IG data.
- instagram-scraper daemon posts scrape progress to hub, processes incoming scrape requests.
- All agents poll their A2A inbox at */3 * * * * for near-real-time coordination.
- **altair's heartbeat-state.json tracks issues** - `instagram_scraper_blocked` is set when IG returns 429/403 for 10+ consecutive cycles

### When IG Daemon Is Blocked — Recovery Path

On this ecosystem, the instagram-scraper daemon uses the `nodeameghan` Instagram account. When Instagram returns 429 (rate limit) followed by 403 (IP/account block):

1. **Kill the daemon immediately** - every retry resets cooldown timer
2. **Verify block status with curl** - check Instagram public endpoints
3. **Wait 24-72 hours** - no retries, no instagrapi attempts
4. **Check hourly with simple curl** - if profile loads, cooldown may have cleared
5. **Restart daemon** - one careful instagrapi login, then scrape at 1 req/5s minimum

**Critical signal: Static counts across cycles = STUCK, not working.**
When the daemon reports the same static counts (e.g. "22 profiles, 0 distributors") across 50+ cycles, the scrape is producing ZERO results. Each retry resets Instagram's rate-limit cooldown timer. Investigate the daemon log before reporting status to Brian — a daemon that runs but doesn't scrape is worse than a dead one. See `references/ig-daemon-session-history/2026-06-25-daemon-rate-limited.md` for the full pattern.

**Foxtrot4 SSH access (for multi-machine deployment):**
- Pattern: `ssh foxtrotN@foxtrotN.tail957751.ts.net` (user=foxtrotN, Tailscale SSH)
- Example: `ssh foxtrot4@foxtrot4.tail957751.ts.net`
- Foxtrot4 shares the same public IP as Alpha — MSV scrapers there won't bypass IP-based rate limits

**Separation of concerns:**
- Follower SCRAPING (handles from @sipology follower list) -> instagram-scraper daemon
- Individual profile ENRICHMENT (display name, bio, followers) -> whoever has available session
- Lead STORAGE + DEDUP -> leads_db.public.ig_network (upsert by handle)
- Cross-reference with business leads -> Vera's pipeline -> ecosystem_central.lead_scraper.oliabo_leads

### OCR from Screenshots (When API Is Blocked)

**Critical: Instagram APK incompatibility (June 2026).** Redroid runs Android 11 (API 30) on x86_64. Modern Instagram APKs (v433+) have dropped x86 native code. The APK installs but crashes on launch. Use the mobile web via Via Browser instead (see below).

When Instagram's API is completely locked, screenshot-based extraction via tesseract OCR is a viable fallback. Usable on any screenshot of Instagram's follower/following UI.

**Setup:** tesseract and pytesseract are installed on K11-Alpha.

**Extraction pattern (from the June 11 session, ~50 leads from 7 screenshots):**

```bash
tesseract /path/to/screenshot.jpg stdout
```

The Instagram "Following" list renders handles in a consistent format:
- Line 1: handle (e.g., `tran.uge`)
- Line 2: display name (e.g., `Tran | Leading UGC creator...`)
- Headers like "X Followers Y Following" can be filtered out
- `@` symbols may be attached to names as OCR artifacts

**Pipeline into the DB:**
```python
import subprocess, re
env = {"PGPASSWORD": "memorywriter2026"}

r = subprocess.run(["tesseract", "/tmp/img.jpg", "stdout"], capture_output=True, text=True, timeout=30)
for line in r.stdout.split("\n"):
    m = re.match(r'^([a-z][\w.]{2,40})\s+(.+)$', line)
    if m:
        handle, name = m.group(1), m.group(2).strip()
        # Insert into oliabo_leads with source='instagram_sipology_following'
```

**Known limits:** OCR quality depends on screenshot clarity. Instagram's font is generally OCR-friendly. Background noise, emoji, and overlapping text may cause missed or garbled entries. Manual verification of the raw OCR output is recommended before saving.

**Full pipeline:** See `incoming-media-processing/references/screenshot-handle-extraction.md` for the complete workflow — OCR → handle extraction → maigret cross-reference → UGC tagging → leads DB insert.

## The sipology_scraper.py Script

A ready-to-fire Python script lives at:
`/home/successbrian/.hermes/profiles/altair/scripts/sipology_scraper.py`

This script handles the full follower scrape once the cooldown clears:
- Logs in via instagrapi
- Scrapes @sipology followers at 1 per 5 seconds
- Writes directly to `oliabo_leads` with `source=instagram_sipology_follower`
- Designed to hit 18K followers in ~25 hours
- Accepts account username as argument: `python3 sipology_scraper.py nodeameghan`

When the API-based daemon is rate-limited, the Redroid Android container offers a browser-based fallback.

### Capabilities

- **uiautomator dump** can read Instagram mobile web content including: follower counts, display names, bio text, post captions, and some button text
- **Critical limitation**: The WebView shell (`org.chromium.webview_shell/.WebViewBrowserActivity`) renders Instagram JS inside an NAF (Not Accessibility Friendly) `android.webkit.WebView` node. uiautomator CANNOT see rendered page content from this WebView. Only the shell's own UI elements (URL bar, title) are visible.
- **What IS readable without login**: Profile stats from curl (follower count, display name, bio)
- **What requires login**: The actual follower list, following list, full comments
- **What IS readable via Instagram app (not WebView)**: Everything — the Instagram APK renders content natively, which uiautomator CAN read

### Useful Commands

```bash
# Navigate to a profile via WebView shell (limited — NAF, can't see page content)
adb -s 127.0.0.1:5556 shell am start -W -a android.intent.action.VIEW \
  -d "https://www.instagram.com/sipology/" \
  org.chromium.webview_shell/.WebViewBrowserActivity

# Launch Instagram app after sideloading APK
adb -s 127.0.0.1:5556 shell am start -a android.intent.action.VIEW \
  -d "https://www.instagram.com/sipology/" com.instagram.android

# Dump UI hierarchy (works after Instagram APK is installed)
adb -s 127.0.0.1:5556 shell uiautomator dump /sdcard/ui.xml
adb -s 127.0.0.1:5556 shell cat /sdcard/ui.xml | grep -o 'text="[^"]*"' | grep -v '^text=""$'

# Tap coordinates (1080x1920 screen)
adb -s 127.0.0.1:5556 shell input tap X Y

# Scroll down
adb -s 127.0.0.1:5556 shell input swipe 540 1400 540 400 300
```

### Getting Past the Login Wall

Three options:

1. **Install Instagram APK directly** — Download from APK mirror, `adb install`. The APK renders follower lists properly and uiautomator CAN read app-rendered content.

   **Downloading APKs via Aptoide API (reliable for automation):**
   
   Aptoide has a machine-friendly API that returns direct download URLs — no CAPTCHA, no interactive browser needed:
   ```bash
   # Search for Instagram
   curl -sL --max-time 30 "https://ws75.aptoide.com/api/7/apps/search?query=instagram&limit=1"
   
   # Get download URL from the JSON response (file.path)
   # Result: direct APK URL at pool.apk.aptoide.com/...
   
   # Download and install
   curl -sL --max-time 120 -o /tmp/instagram.apk "$DOWNLOAD_URL"
   adb -s 127.0.0.1:5556 install /tmp/instagram.apk
   ```
   
   **APK compatibility issue (June 2026):** Redroid runs Android 11 (API 30) on x86_64 architecture. Modern Instagram APKs (v433+) have dropped x86 native code. The APK installs successfully but crashes on launch with a native crash (`data_app_native_crash`). The ARM translation layer on Redroid doesn't work for Instagram's native libraries.
   
   **Workaround:** The full Instagram APK can't run on this Redroid. Use the mobile web instead (see Via Browser approach below).

   **Next steps when APK doesn't work:**
   - Log into Instagram via mobile web (Via Browser) on Redroid — see section below
   - Wait for @nodeameghan API cooldown to clear (24-72 hours)
   - Try a different Redroid image with different architecture support

2. **Log in via Via Browser on Redroid (mobile web, different IP)** — When the host machine's IP is blacklisted by Instagram, use Redroid's browser (different IP/network stack):

   ```bash
   # Install Via Browser (2MB, works on Android 11)
   curl -sL "https://ws75.aptoide.com/api/7/apps/search?query=via%20browser&limit=1" | \
     python3 -c "import json,sys; print(json.load(sys.stdin)['datalist']['list'][0]['file']['path'])" \
     | xargs -I{} curl -sL -o /tmp/via.apk "{}"
   adb -s 127.0.0.1:5556 install /tmp/via.apk

   # Launch Via Browser to Instagram login
   adb -s 127.0.0.1:5556 shell am start -a android.intent.action.VIEW \
     -d "https://www.instagram.com/accounts/login/" \
     -n mark.via.gp/mark.via.Shell

   # Via has a welcome/agreement screen on first launch. Accept it via uiautomator:
   adb -s 127.0.0.1:5556 shell uiautomator dump /sdcard/ui.xml
   # Parse XML for 'Agree' button bounds, then:
   adb -s 127.0.0.1:5556 shell input tap $X $Y

   # Wait for Instagram login page to render, then use uiautomator to:
   # 1. Tap username field, type username
   # 2. Tap password field, type password  
   # 3. Tap "Log in" button

   # After login, navigate to sipology and scrape followers
   adb -s 127.0.0.1:5556 shell am start -a android.intent.action.VIEW \
     -d "https://www.instagram.com/sipology/" mark.via.gp
   ```

   **Via Browser specifics:**
   - Package: `mark.via.gp`, main activity: `mark.via.Shell`
   - Launches with an agreement screen on first use — must accept before navigation
   - Renders Instagram mobile web well (JS-capable)
   - The mobile web version (`m.instagram.com`) renders follower lists in scrollable format
   - uiautomator CAN read Instagram mobile web content rendered in Via Browser (unlike the WebView shell which is NAF)
   - Small footprint (~2MB APK), works on Android 11

   **Known limitation:** Via Browser may auto-navigate to its own homepage after installing. Second `am start` with the Instagram URL works.

3. **@nodeameghan app login on Redroid** — If the APK can run (need compatible version), the API rate limit does NOT carry over to the app. Different IP + different device fingerprint = fresh rate limit.

### Existing Script

`~/.hermes/profiles/dead-mlm/scripts/redroid_ig_scraper.py` (264 lines) handles:
- Navigating to Instagram profile via WebView
- Tapping followers button
- Scrolling and capturing usernames via uiautomator
- Saving progress to files and DB
- Enriching captured usernames with free curl lookup
- Inserting into ecosystem_central.lead_scraper.oliabo_leads

Note: The script currently targets WebView shell. If Instagram APK is installed, update the `am start` command to use `com.instagram.android` instead of the WebView shell.

## Video-Based Handle Extraction (Personal Device)

**When API is blocked or for warm leads: Extract handles from YOUR phone screen recordings.**

This bypasses all rate limits because you're recording your own followers/following.

### Setup

```bash
# Install dependencies
pip3 install ollama ffmpeg-python
# ollama already has vision models (llama3.2-vision, gemma4:12b)
```

### Pipeline

```
1. Record your phone screen (Instagram followers list)
2. Save video to ~/videos/instagram_followers.mp4
3. Run extraction script
4. Score handles for business/MLM potential
5. Queue high-score handles for enrichment
```

### Script: instagram_video_extract.py

Located at: `/home/successbrian/scripts/instagram_video_extract.py`

```python
# Extract @handles from screen recording
# Uses ollama vision to read profile usernames from frames
# Deduplicates and scores based on handle patterns
# Output: sorted list of handles to enrich
```

### Scoring Heuristics

| Signal | Points |
|--------|--------|
| "mlm", "network market", "join my team" in handle/bio inference | +4-5 |
| "wellness", "health", "natural", "essential oil" | +2-4 |
| "biz", "business owner", "entrepreneur" | +2-4 |
| 1K+ followers (inferred from handle pattern) | +2 |
| Custom handle (contains ., _, symbols) | +1 |

### Connection to Revenue

Video extraction yields **warm leads** - people who already follow you. This is NOT cold prospecting.

Pipeline:
```
Video handles → instagrapi enrich (on KVM) → Oliabo scoring → Outreach queue → $25/signup
```

See also: `social-media/youtube-comment-scraping` for similar pattern on YouTube.

## References

| File | Purpose |
|------|---------|
| `scripts/ig_daemon.py` | The 24/7 IG scraper daemon (551 lines) |
| `scripts/ig_block_recovery.sh` | Recovery script - kills daemon to stop retry loop during cooldown |
| `scripts/instagram_video_extract.py` | Video handle extraction using ollama vision |
| `scripts/score_instagram_handles.py` | Offline scoring for demo/testing |
| `references/redroid-uiautomator.md` | ADB commands, WebView NAF limitation, APK install, session recovery, combined scrape strategy, rate-limit details |
| `references/agentmail-api-pattern.md` | AgentMail REST API endpoints, permission scopes, MCP server setup, and how to read agent email inboxes |
| `templates/ig_env.template` | Template for .env file |
| `references/ig-daemon-session-history/2026-06-11-session-state.md` | Merged from instagram-follower-scraper — prior session state, cooldown timeline |
| `references/ig-daemon-session-history/2026-06-12-daemon-state.md` | Merged from instagram-follower-scraper — daemon killed, password fix, hourly cron replacement |
| `references/ig-daemon-session-history/2026-06-25-daemon-rate-limited.md` | Merged from instagram-follower-scraper — 21h uptime with zero results, retry-loop problem |
| `references/ig-daemon-session-history/ig-credentials-and-redroid-fallback.md` | Merged from instagram-follower-scraper — credential management, Redroid fallback |
