---
name: social-vetting-free-tools
description: "Using holehe, maigret, and Instagram scraping to vet leads — find social accounts, follower counts, bios, categories, link-in-bio"
version: 1.3.0
author: Oliabo Edina Agent / SuccessBrianOS
---

# Social Media Vetting — Free Tools

## Tool 1: holehe — Email-to-Social Account Detection
**Location:** `~/.hermes/profiles/oliabo-edina/home/.local/bin/holehe`

Checks if an email is registered on 121 platforms via password-reset simulation.

```bash
holehe email@domain.com
```

Output marks:
- `[x]` or `[+]` — account EXISTS on that platform
- `[-]` — account NOT found

High-value platforms holehe checks: Instagram, Facebook, Twitter/X, LinkedIn, TikTok, Snapchat, Pinterest, GitHub, Reddit, Discord, Telegram

**Usage in Python:**
```python
import subprocess
r = subprocess.run([HOLEHE_PATH, email], capture_output=True, text=True, timeout=30)
for line in r.stdout.split('\n'):
    if line.startswith('[x]') or line.startswith('[+]'):
        site = line.split()[1]
        print(f"Found on: {site}")
```

## Tool 2: Instagram Public Profile Scraper

**Two approaches — prefer Method A (API) over Method B (HTML scraping).**

### Method A: Instagram Web API (JSON, no login)
Faster and cleaner than HTML parsing. Uses Instagram's internal web profile API endpoint.

```bash
curl -sL "https://www.instagram.com/api/v1/users/web_profile_info/?username=USERNAME" \
  -H "X-IG-App-ID: 936619743392459" \
  -A "Mozilla/5.0" --max-time 10
```

Returns structured JSON with:
- `user.biography` — profile bio text
- `user.edge_followed_by.count` — follower count
- `user.edge_follow.count` — following count
- `user.edge_owner_to_timeline_media.count` — total posts
- `user.edge_owner_to_timeline_media.edges[0].node` — latest post data (caption, taken_at_timestamp)
- `user.is_business_account` — boolean
- `user.business_category_name` — category (e.g. "Health/Wellness")
- `user.is_verified` — boolean
- `user.external_url` — link in bio
- `user.full_name` — display name

The `X-IG-App-ID: 936619743392459` header is required. Without it, the API returns an error. This app ID belongs to Instagram's web client and stays stable.

**Python example:**
```python
import json, urllib.request
req = urllib.request.Request(
    f"https://www.instagram.com/api/v1/users/web_profile_info/?username={username}",
    headers={"X-IG-App-ID": "936619743392459", "User-Agent": "Mozilla/5.0"}
)
with urllib.request.urlopen(req, timeout=10) as r:
    data = json.loads(r.read())
    user = data.get("data", {}).get("user", {})
    followers = user.get("edge_followed_by", {}).get("count")
    following = user.get("edge_follow", {}).get("count")
    posts = user.get("edge_owner_to_timeline_media", {}).get("count")
    bio = user.get("biography")
    is_business = user.get("is_business_account")
    category = user.get("business_category_name")
    latest_post_ts = None
    edges = user.get("edge_owner_to_timeline_media", {}).get("edges", [])
    if edges:
        latest_post_ts = edges[0].get("node", {}).get("taken_at_timestamp")
        # Convert: datetime.fromtimestamp(latest_post_ts)
```

### Method B: HTML Page Scraping (fallback)
Use when the API method returns errors. Instagram serves profile data in meta tags and `__INITIAL_STATE__` JSON.

```python
import re, json, subprocess
cmd = ["curl", "-sL", "--max-time", "10", 
       "-A", "Mozilla/5.0",
       f"https://www.instagram.com/{username}/"]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
html = r.stdout

# Follower count from og:description
desc = re.search(r'og:description" content="([^"]+)"', html)

# Bio from name="description" meta
bio = re.search(r'name="description" content="([^"]+)"', html)

# Richer data from __INITIAL_STATE__ JSON
json_data = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', html, re.DOTALL)
if json_data:
    user = json.loads(json_data.group(1)).get('user', {})
    biography = user.get('biography', '')
    followers = user.get('edge_followed_by', {}).get('count', '?')
    following = user.get('edge_follow', {}).get('count', '?')
    posts = user.get('edge_owner_to_timeline_media', {}).get('count', '?')
    verified = user.get('is_verified', False)
    is_business = user.get('is_business_account', False)
    category = user.get('business_category_name', '')
    external_url = user.get('external_url', '')
    full_name = user.get('full_name', '')
```

### Activity Date — Critical Data Point
The API's `taken_at_timestamp` on the latest post reveals how recently the lead was active. This is often more valuable than follower count for lead quality assessment.

```python
from datetime import datetime
ts = latest_post_ts  # Unix timestamp from API
last_active = datetime.fromtimestamp(ts)
days_ago = (datetime.now() - last_active).days
# >365 days = stale, low engagement
# <30 days = actively posting
```
A high-follower account that hasn't posted in 2+ years is a cold lead.

**Data you get for free:**
| Field | Method | Example |
|-------|--------|---------|
| Follower count | API or meta | 3,430 |
| Following count | API or meta | 2,787 |
| Post count | API or meta | 1,152 |
| Bio text | API or meta | "Norwex Consultant" |
| Business category | API | "Health/Wellness" |
| External URL | API | linkin.bio/... |
| Verified status | API or meta | True/False |
| Latest post date | API (timestamp) | January 2024 |

## Tool 3: maigret — Username Search Across 3000+ Sites
**Location:** `~/.hermes/profiles/oliabo-edina/home/.local/bin/maigret`

Searches for a username across thousands of websites.

```bash
maigret username
maigret --top-sites 100 username  # Just top 100 sites for speed
maigret --site instagram username  # Check specific site
```

**⚠️ Timeout warning (June 10, 2026):** `maigret` with default settings (3000+ sites) **consistently times out after 120 seconds.** Even `--top-sites 100` timed out at 90s. The tool is unreliable for real-time vetting in this environment. For production use:
- Set generous timeouts (180s+)
- Use `--top-sites 50` or fewer for faster results
- Accept that maigret may not complete — holehe + Instagram API are faster alternatives

Good for: verifying if a guessed username is actually the right person by seeing if it's consistent across platforms.

### maigret Timeout Pitfall
maigret with `--top-sites 100` regularly exceeds a 120s timeout. With `--top-sites 50` it still times out at 90s. The tool checks 3000+ sites sequentially and many are slow.

**Workarounds:**
- Run maigret in the background with a generous timeout (300s+) if you need full results
- Use holehe FIRST (faster, email-based, 121 platforms in 10s) to find which platforms an email is registered on
- Only run maigret when you need to confirm a specific username on a specific site: `maigret --site instagram username`
- Accept that maigret is unreliable in interactive sessions; prefer holehe for the initial pass

## Finding Instagram Usernames from Emails
The hardest problem. Free tool approaches:

1. **Email local part as username** — try `email.split('@')[0]`
2. **Google search** — `curl "https://www.google.com/search?q=email+instagram"`
3. **Name patterns** — firstname, firstname.lastname, firstname_lastname
4. **maigret** — search potential usernames across sites

**Limitation:** Username guessing is unreliable for common names. Browser-based login (redroid + Instagram app) needed for exact search-by-email.

### Instagram Profile via Unofficial API (No Login Required)

The Instagram web API endpoint provides richer data than page-scrape approaches:

```python
import requests, json

headers = {
    "X-IG-App-ID": "936619743392459",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
}
resp = requests.get(
    f"https://www.instagram.com/api/v1/users/web_profile_info/?username={username}",
    headers=headers, timeout=10
)
user = resp.json().get("data", {}).get("user", {})
```

**Data available:**
| Field | Path | Example |
|-------|------|---------|
| Business account | `user.is_business_account` | False |
| Business category | `user.business_category_name` | "Health/Wellness" |
| Bio | `user.biography` | "Norwex Independent Consultant" |
| External URL | `user.external_url` | "http://succeedandshine.com/" |
| Follower count | `user.edge_followed_by.count` | 3430 |
| Following count | `user.edge_follow.count` | 2787 |
| Post count | `user.edge_owner_to_timeline_media.count` | 1152 |
| Verified | `user.is_verified` | False |
| Latest post timestamp | `edges[0].node.taken_at_timestamp` | 1706188094 |
| Latest caption | `edges[0].node.edge_media_to_caption.edges[0].node.text` | "When I let my sweet girl..." |

**Activity assessment:** Convert timestamp to check recency:
```python
from datetime import datetime
last = datetime.fromtimestamp(taken_at)
days_ago = (datetime.now() - last).days
# >365 days = inactive, >90 days = stale
```

### Batch Automation — 24/7 Social Vetter Cron (June 10, 2026)

Runs every 30 min (`oliabo-social-vetter`, no_agent). Script: `~/.hermes/scripts/vet-emails.py`. Takes 20 DISTINCT emails per cycle, runs holehe on each, stores found platforms:

```python
emails = get_20_untested()  # skip sentry/2x-min/image emails
for email in emails:
    r = subprocess.run([HOLEHE, email], capture_output=True, text=True, timeout=30)
    for line in r.stdout.split('\n'):
        if line.startswith('[+]'):
            platform = line.split()[1]
            results[platform] = extra_text
    store_results_to_db(email, results)  # -> people.social_profiles or oliabo_leads.metadata
```

Stores via `||` jsonb merge. Rate-limited (`[x]`) is expected for most. Focus on `[+]` hits — ~2-5 per 20 emails. Do NOT retry rate-limited emails same cycle.

### holehe Enrichment — Interpreting Results

holehe checks 121+ platforms. Output markers:
- `[+]` — Account EXISTS (confirmed)
- `[x]` — Rate limited (can't determine — most common)
- `[-]` — Account NOT found

**High-value confirmed hits:**
- `[+] twitter.com` — Has Twitter/X
- `[+] eventbrite.com` — Hosts/attends events (great for recruitment)
- `[+] en.gravatar.com` — Gravatar with display name
- `[+] wordpress.com` — Could have a blog
- `[+] spotify.com` / `[+] office365.com` — Personal account indicators

Most results are `[x]` (rate limited). Focus on the `[+]` hits.

**⚠️ Instagram false-negative pitfall:** holehe shows `[x]` (rate limited) for Instagram even when the person HAS an active Instagram account. Confirmed with Kris Holbrook (krisecochick@gmail.com, June 10 2026) — holehe returned `[x] instagram.com` but the Instagram API returned a full profile with 3,430 followers. Instagram's rate-limiting on password-reset checks is aggressive. Never conclude "no Instagram" from a `[x]` result. Always try the Instagram API directly using the email local part or name-based username guess.

## Follower Count Confidence Assessment
When you find an Instagram profile, assess if it's the RIGHT person:

| Confidence | Criteria |
|-----------|----------|
| 95%+ | Username contains business name, email domain matches |
| 75% | Username is unique, follower count matches expected scale |
| 50% | Generic username (first name only) — needs Vera verification |
| 25% | "Create an account" page or Instagram login wall — wrong username |

## Credential Security
Store Gmail app password in profile-specific secrets:
`~/.hermes/profiles/oliabo-edina/secrets/gmail.env` (chmod 600)
Never share via A2A, logs, or session output.

### ⚠️ Instagram Handle-Guessing Pitfall (June 10, 2026)
Email-local-part as Instagram handle is unreliable. `alynch` could be Andrew Lynch, not Anastasia Lynch. Always verify profile contents before associating:

```python
# Check if the Instagram profile name matches our lead
req = urllib.request.Request(f"https://www.instagram.com/api/v1/users/web_profile_info/?username={handle}",
    headers={"X-IG-App-ID": "936619743392459", "User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=5) as r:
    data = json.loads(r.read())
    full_name = data.get("data", {}).get("user", {}).get("full_name", "")
    # Does full_name match the lead's name? If not, it's the wrong person.
```

**Handle patterns to try** (in order of reliability):
1. `email_local_part` (lowest reliability — often wrong person)
2. `first.last` (john.doe — moderate)
3. `firstlast` (johndoe — moderate)
4. `first_last` (john_doe — moderate)
5. `first` only (john — lowest, too generic)

**Confidence assessment after finding a profile:**
- 95%: Bio/name mentions the lead's business or location
- 50%: Generic handle with no identifying info — flag as "needs verification"
- 25%: Profile title doesn't match at all — wrong person, do NOT associate

## Vetting Pipeline
```
1. Lead stored (status='new')
2. Run holehe on email → detects Instagram, Twitter, etc.
3. Try to find Instagram username (Google, email local, name patterns)
4. Scrape Instagram profile via API Method A → followers, posts, bio, latest post date
5. If 95% confident match → store social links + instagram_stats in metadata jsonb
6. If uncertain → set status='vetting' for Vera to verify
7. Vera verifies → updates status to 'new' (confirmed) or resolves
```

## Social Data Storage

All social data stored IN `lead_scraper.oliabo_leads` metadata jsonb column.

```json
{
  "social_links": {
    "instagram": "https://instagram.com/handle",
    "facebook": "https://facebook.com/handle",
    "twitter": "confirmed_via_holehe (handle unknown)",
    "gravatar": "https://gravatar.com/emailhash"
  },
  "instagram_stats": {
    "followers": 3430,
    "following": 2787,
    "posts": 1152,
    "bio": "Display name (@handle)",
    "latest_post_taken_at": 1706188094
  }
}
```

**Worked example (Kris Holbrook, June 10 2026):**
- holehe confirmed accounts on: Twitter, Eventbrite, Spotify, WordPress, Gravatar, Office365
- Instagram API scrape: 3,430 followers, 2,787 following, 1,152 posts, latest post Jan 2024
- Social links from blog page: Facebook, Instagram, Pinterest, YouTube
- Stored in metadata jsonb on the lead record
- Quality score: 96 (high-value MLM connector, but inactive since early 2024)

The `status` field tracks pipeline stage: 'new' (ready for outreach) or 'vetting' (needs Vera).

## Multi-Level Vetting Pipeline (June 10 Architecture)

After holehe confirms which platforms a lead is on, a deeper enrichment cycle checks the actual profiles. This runs as a separate 30-min cron (`oliabo-deep-dive`, `~/.hermes/scripts/deep-dive.py`).

### Level 1: holehe (what platforms they're on)
Already documented above. Run batch on 20 Edina emails per 30-min cycle. Flag with `metadata->>'holehe_checked' = 'yes'`.

### Level 2: Deep Dive (check actual profiles)
After holehe finds platforms, `deep-dive.py` checks 3 leads per cycle for:

**Twitter** — Try common handle patterns:
- `email_local_part` (alynch → @alynch)
- `firstlast` (anastasialynch → @anastasialynch)
- `first_last` (anastasia_lynch → @anastasia_lynch)
- `first` (anastasia → @anastasia)

Check via nitter.net:
```python
req = urllib.request.Request(f"https://nitter.net/{handle}", headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=5) as r:
    html = r.read().decode()
    title = re.search(r'<title>([^<]+)', html)
    if title and 'nitter' not in title.group(1).lower():
        # Found real profile
```

**⚠️ Handle-guessing pitfall:** Email-local-part as handle is unreliable. `alynch` could be Andrew Lynch, not Anastasia Lynch. Always check the profile title/bio to confirm identity.

**Instagram** — Same handle patterns, verified via API:
```python
req = urllib.request.Request(f"https://www.instagram.com/{handle}/", headers=...)
with urllib.request.urlopen(req, timeout=5) as r:
    html = r.read().decode()
    desc = re.search(r'og:description" content="([^"]+)"', html)
    if desc and handle in desc.group(1).lower():
        # Likely the right person
```

**LinkedIn** — SearXNG search for name + city:
```python
q = f'"{name}" linkedin Edina Minnesota'
url = f"http://100.118.196.66:8888/search?q={quote(q)}&format=json"
# Check results for linkedin.com/in/ URLs
```

**Gravatar/WordPress blog** — If holehe found `en.gravatar.com`, extract the blog name:
```
en.gravatar.com / FullName blogname / https://gravatar.com/blogname
→ Blog at https://blogname.wordpress.com
```

### Level 3: Meghan's Enricher Pipeline
After vetted, leads enter enrichment via `enricher_status` field on `lead_scraper.people`:
```
'pending'    → Ready for pull by Meghan's system
'processing' → Currently being enriched
'enriched'   → Email/phone/social returned
'failed'     → Could not enrich
```
Meghan's enricher queries `lead_scraper.oliabo_leads WHERE status = 'pending'` directly from PostgreSQL to pull names. No more 15-min dump via cron. The `enricher_status` field on `lead_scraper.people` tracks the lifecycle within her system. Results are written back as enriched records with status → `'new'` when ready for email outreach.

### Complete Flow
```
Name found → pending_export
  → holehe (20/cycle, 30min) → platforms stored
  → deep-dive (3/cycle, 30min) → profiles checked
  → Meghan enricher pulls from DB → enriched
  → ready_to_send for email outreach
```

## Special Case: Resolving Shared Emails via Social Lookup

When the same email is linked to multiple leads (common with family accounts), use social vetting to resolve which lead actually owns the email:

### Workflow

1. `email-shared-resolver.py` identifies shared emails (same email → multiple lead_ids)
2. Runs `holehe` on the email to find which platforms it's on
3. Tries Instagram API with email local part as username → gets `full_name`
4. Compares Instagram `full_name` against the lead names linked to that email
5. If one lead's name matches → keep email on that lead, **unlink from others** (DELETE from `lead_emails` where it doesn't belong)
6. If no match → leave email on all leads (can't determine who's right)

### Implementation

The `email-shared-resolver.py` script at `~/.hermes/scripts/email-shared-resolver.py` does all of this. It uses:
- `holehe` for platform detection
- Instagram API (`X-IG-App-ID: 936619743392459`) for profile name/bio
- Fuzzy name matching (first+last comparison)

Run: `python3 /home/successbrian/.hermes/scripts/email-shared-resolver.py`

### Key Insight for Social Vetting

This is a new use case for social vetting: not just "is this lead active?" but "does this email actually belong to this person?" — identity verification rather than engagement scoring.
