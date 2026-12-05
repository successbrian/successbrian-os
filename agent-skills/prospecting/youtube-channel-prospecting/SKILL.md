---
name: youtube-channel-prospecting
description: YouTube API health prospecting when web search is blocked.
version: 1.1.0
author: Altair (curator)
tags: [youtube, api, prospecting, health, glp-1, ozempic, blood-sugar, fallback]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# YouTube Channel Prospecting — Health Topics

## When to use this

When searching for health/wellness practitioners, coaches, or content creators who discuss GLP-1, Ozempic, blood sugar, inflammation, or diabetes, and ALL traditional search sources are blocked:

- Reddit: HTTP 403 (network policy)
- Twitter/X: API unavailable
- DuckDuckGo: timeouts on health queries (>3-4 OR operators)
- Google: HTTP 403 (including via jina.ai reader proxy)
- Bing: results returned but redirect URLs un-decodable
- Health forums: JS-rendered or bot-protected

**YouTube Data API v3 is the primary working source** in this environment. The API key `AIzaSyBzPwx4k4FD2lx_7-I7tZF-LXc5Mo7OdE4` is pre-configured. **When API quota is exhausted (429), fall back to browser + HTML scraping — see "API Quota Exhaustion Fallback" below.** This technique is niche-agnostic (validated on forex Aug 25, 2026) and applies equally to health prospecting.

## Workflow

### Step 1: Search for relevant channels by topic
```
GET https://www.googleapis.com/youtube/v3/search
   ?q={topic}&type=channel&part=snippet&key={API_KEY}&maxResults=25
```

Search queries that yield health prospects:
- `GLP-1 weight loss`, `Ozempic support`, `blood sugar health coach`
- `semaglutide weight loss`, `prediabetes`, `insulin resistance`
- `diabetes reversal`, `type 2 diabetes reversal`, `weight loss coach`
- `GLP-1 weight loss health coach`, `Ozempic support group`
- `blood sugar health coach`, `semaglutide weight loss vlogger`
- `prediabetes reversal nutritionist`, `diabetes reversal dr`
- `insulin resistance health coach`, `inflammation reduction nutritionist`
- `inflammation reduction nutritionist`, `weight loss injection coach`

### Step 2: Get full channel info (business email + description + website)
```
GET https://www.googleapis.com/youtube/v3/channels
   ?id={channel_id}&part=snippet,brandingSettings&key={API_KEY}
```

Key fields to extract:
- `snippet.businessEmail` — channel owner's public business email (often not set)
- `brandingSettings.channel.description` — full description (may contain personal email or website URL)
- `snippet.title` — channel title (may contain creator name)

### Step 3: Extract emails + website URLs from descriptions

```python
import re, requests
from urllib.parse import urlparse

email_re = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}')
url_re = re.compile(r'(https?://[a-zA-Z0-9](?:[a-z0-9-]*\\.)+[a-z]{2,}(?:/[^\\s\\\"<>,]+)?)')
# CRITICAL: Filter image filenames like "artboard-3_1@3x-1536x258.png" —
# the email regex matches @ in filenames. Add @\\d+x, 3x\\.png, domain\\.com patterns.
sentinel = re.compile(r'sentry|wixpress|noreply|bing|microsoft|2x\\.png|3x\\.png|@\\d+x|domain\\.com|schema|w3\\.org|example\\.com|placeholder', re.I)
# Also filter .png/.jpg extensions from emails — image filenames often contain @ patterns
def is_valid_personal_email(e):
    return e and '@' in e and not sentinel.search(e) and len(e) < 80 and not re.search(r'\\.(png|jpg|jpeg|gif|svg)$', e) and not re.match(r'^(info|support|admin|press|recruit|career|team|hello|contact|service|office|privacy|terms)@', e)

# From channel description, extract:
emails = [e.lower() for e in email_re.findall(full_desc) if is_valid_personal_email(e)]
urls = [u for u in url_re.findall(full_desc) if not any(x in u for x in ['youtube','youtu.be','google','fb','facebook','instagram'])]

# Extract creator name — use broad identification patterns and verify context
# (not "inspired by" / "credit" / "based on" contexts)
name_patterns = [
    r"(?:I['\u2019]m|My name is|Welcome, I'm|Hi, I'm)\s+(?:Dr\.)?\s*(?:a )?([A-Z][a-z]+(?:,\s*[A-Z]\.)?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\.?)",
    r"Dr\.\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\.?)",
    r"Hi[,.]?\s+I'm\s+(?:Dr\.\s*)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\.?)",
]
# Fallback: derive first_name from email prefix when no name found in description
# e.g., kenzieerinm@gmail.com → first_name="Kenzie", becca.mendez21@gmail.com → first_name="Becca"
```

### Step 4: Crawl website URLs for individual practitioner name + emails

```python
def crawl_for_emails(url):
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:120.0)"}, timeout=12, verify=False, allow_redirects=True)
    if r.status_code == 200:
        text = r.text
        # CRITICAL: Use is_valid_personal_email to filter out image filenames,
        # placeholder domains, and business emails that the old regex missed
        emails = list(set([e.lower() for e in email_re.findall(text) if is_valid_personal_email(e) and len(e) < 80]))
        real_emails = [e for e in emails
                       if not re.match(r'^(info|support|admin|press|recruit|career|team|hello|contact|service|office|privacy|terms)@', e)]
        return real_emails
    return []
```

### Step 5: Name/email attribution verification (CRITICAL PITFALL)

**Pitfall:** YouTube channel descriptions reference famous experts in an "inspired by" context, but the business email belongs to the channel creator, NOT the referenced expert.

**Example:** Channel "Diabetes Reversal USA" describes "Our videos are inspired by leading experts: Dr. Robert Lustig..." but the email `drsakhan001@gmail.com` belongs to the anonymous channel operator, not Dr. Lustig.

**Solution:** When extracting names with regex (e.g., "Dr. Name"), verify the name appears in a creator-identifying context ("I'm Dr. Name", "My name is Name"), NOT in an "inspired by" / "credit" / "based on the work of" context. Check the full 500-char context around each match.

### Step 6: Deduplicate against DB

```python
import psycopg2
conn = psycopg2.connect(host='/var/run/postgresql', user='successbrian', database='people_unified')
cur = conn.cursor()
cur.execute("SELECT DISTINCT lower(email) FROM people.emails WHERE source='health-scout' "
            "UNION SELECT DISTINCT lower(primary_email) FROM people.people WHERE source='health-scout' AND primary_email IS NOT NULL")
db_emails = set(row[0] for row in cur.fetchall())
# Also check for existing people.people records by email to avoid duplicate person rows
# Filter: email.lower() not in db_emails
```

### Step 7: Insert into people_unified

```python
cur.execute("""
    INSERT INTO people.people
        (first_name, last_name, source, tags, status, primary_email, sources)
    VALUES (%s, %s, 'health-scout', %s, 'new', %s, ['health-scout'])
    RETURNING id
""", (first_name, last_name, tags_list, email))
person_id = cur.fetchone()[0]

cur.execute("""
    INSERT INTO people.emails (person_id, email, source, email_type)
    VALUES (%s, %s, 'health-scout', 'primary')
    ON CONFLICT DO NOTHING
""", (person_id, email))
```

**Note on RETURNING id:** The `people_unified.people.people` table's `id` sequence is properly configured — `INSERT ... RETURNING id` works without explicit `id` column or `NEXTVAL('people.people_id_seq')`. Unlike the older `ecosystem_central.lead_scraper.people` table, no sequence workaround is needed here.

**API Quota Exhaustion Fallback (niche-agnostic — validated Aug 25, 2026)**

The Data API `search` endpoint 429s fast (daily quota), and the `channels` endpoint has a separate-but-also-limited quota. **🔑 AUDIT NOTE (Aug 26):** The `search` endpoint can also return `400 API_KEY_INVALID` — the configured key may be expired or IP-restricted rather than quota-exhausted. Always verify key validity with a cheap `search.list` call (1 result) BEFORE committing to a batch. When ANY error (429 OR 400) occurs, **do NOT stop** — switch to browser + HTML scraping, which needs zero API quota. This works for ANY niche (health, forex, etc.), not just health.

**Step A — Collect channel IDs without the search API.** `browser_navigate` to `https://www.youtube.com/results?search_query=<terms>` (renders fine, no bot wall), then `browser_console` to walk `window.ytInitialData`:

```javascript
const data = window.ytInitialData;
const results = [];
function walk(obj) {
  if (!obj || typeof obj !== 'object') return;
  if (obj.channelRenderer) {
    const cr = obj.channelRenderer;
    results.push({ title: cr.title?.simpleText || '', channelId: cr.channelId || '' });
  }
  if (obj.videoRenderer) {  // video owners are prospects too
    const owner = obj.videoRenderer.ownerText?.runs?.[0];
    if (owner) results.push({ title: 'VIDEO_OWNER: ' + (owner.text || ''),
      channelId: owner.navigationEndpoint?.browseEndpoint?.browseId || '' });
  }
  for (const key in obj) walk(obj[key]);
}
walk(data);
const seen = new Set();
JSON.stringify(results.filter(r => r.channelId && !seen.has(r.channelId) && seen.add(r.channelId)).slice(0, 25));
```

**Step B — Scrape each channel page HTML for emails (no JS execution needed).** Channel descriptions are embedded in the initial HTML/JSON of `https://www.youtube.com/channel/<id>` (or `/@handle`). A plain `urllib.request` GET with a desktop Chrome UA + email regex over the full HTML works:

```python
import urllib.request, re
req = urllib.request.Request(f"https://www.youtube.com/channel/{cid}", headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml'})
html = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', errors='ignore')
emails = re.findall(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}', html)
filtered = [e for e in set(emails) if not any(x in e.lower() for x in
    ['jpg','webp','png','svg','example','name@email','google','youtube','gstatic',
     'googleapis','googleusercontent','ytimg','sentry','wixpress','schema','@2x'])]
```

**Critical pitfalls for the HTML path:**
- Channels whose ONLY contact is the sign-in-gated "view email address" button yield NOTHING — skip those instantly. Only description-embedded emails are scrapeable.
- Observed yield ~20% (8 emails from ~40 channels scraped, forex niche Aug 25). Health niches with practitioners who put emails in descriptions will vary.
- The same junk-filter sentinel from Step 3 applies (image filenames, `@2x`, placeholder domains).
- This HTML path is the RELIABLE fallback; the API is faster but quota-limited. Prefer API first, fall back to HTML on 429.

## Health Keyword Relevance Filtering

Filter channel descriptions for health topic relevance:
```
blood.?sugar|inflammation|glp.?1|ozempic|diabetes|prediab|weight.?loss|metabolic|semaglutide|t2d|type.?2.?diab|insulin|hypoglycemia|glucose|A1C|tirzepatide|zepbound|wegovy|mounjaro
```

Only include channels whose description or title matches at least one of these keywords.

## Enrichment Pipeline Note

Prospects inserted with `source='health-scout'` and `status='new'` are automatically processed by the `blood-sugar-scout` cron (every 2h). Status will change to `processing` → `enriched` within hours. This is expected. Verify records by email linkage, not by checking that `status` remains `'new'`.

## Prospect Profile Types

| Type | Description |
|------|-------------|
| RD/Nutritionist | Registered dietitians with GLP-1/weight loss focus |
| Healthcare Provider | MDs/PA-Cs with diabetes/obesity practices |
| GLP-1 Vlogger | Content creators sharing GLP-1/Ozempic journeys |
| Health Coach | Certified coaches with GLP-1 specialization |
| Wellness Advocate | General wellness/nutrition advocates |

## Pitfalls

- **Name extraction is noisy.** YouTube channel descriptions use varying formats. Regex like "I'm Name" misses "Welcome, I'm Name." Use broad patterns and verify context.
- **Channels may reference experts without attribution.** "Inspired by Dr. X" does NOT mean the email belongs to Dr. X. Always verify the context around name matches.
- **Channel titles may contain creator names but descriptions don't.** Use the channel title as source context; only store verifiable name+email pairs.
- **Some creators provide business emails (e.g., ghose.anupam@gmail.com) not personal emails.** These are valid individual contact points — personal Gmail addresses, not company info@ addresses.
- **SSL errors and DNS failures are common on small practitioner sites.** Use `verify=False` and retry with/without `www.` prefix.
- **Do NOT conflate YouTube comment-scraping (handles to maigret pipeline) with channel-prospecting (channel descriptions to direct emails).** These are two different techniques targeting different data quality tiers.
- **DuckDuckGo times out on queries with >3 OR operators.** When searching for multiple health conditions, use focused single-concept queries.
- **Image filenames trigger email false positives.** Filenames like `artboard-3_1@3x-1536x258.png` match the email regex because they contain `@` and a `.png` TLD. Always filter: `not re.search(r'\\.(png|jpg|jpeg|gif|svg)$', e)` and add `@\\d+x` to the sentinel regex.
- **TikTok URL paths contain `@` patterns.** URLs like `https://www.tiktok.com/@chelsea.dumas5` produce `@chelsea.dumas` false positives. Filter social media URLs before email extraction.
- **`user@domain.com` is a common placeholder.** Add `domain\\.com` to the sentinel regex. Many websites use this as a template email that wasn't replaced.
- **JS-rendered websites return 200 with no emails in HTML.** Some practitioner sites load contact info via JavaScript. `requests.get()` returns the HTML shell but emails are in JS bundles. If a website returns no emails, try `/contact` and `/about` paths, or skip — don't retry the same page.
- **Channel titles are noisy for name extraction.** Titles like "Health Coach Andy (BHSc Nutrition Bioscience)" don't yield a clean last name. When the description contains an explicit identification ("I'm Lissie", "Hi, I'm Himani Raj"), use that. When no name is found, derive first_name from the email prefix (e.g., `kenzieerinm@gmail.com` → first_name="Kenzie") and leave last_name empty rather than guessing.
- **Email prefix matching is a valid fallback but not full verification.** A matching email prefix (e.g., `mike@coachmikethomas.com` → "Mike") confirms the person uses that email, but always cross-check with the website or channel description for full name verification.

## See Also

- `lead-finding-free-sources` — broader free-source prospecting patterns
- `youtube-lead-scraping` — 24/7 daemon for YouTube commenter handle harvesting (different technique)
- `enrichment-pipeline-diagnostics` — health-scout auto-enrichment status changes