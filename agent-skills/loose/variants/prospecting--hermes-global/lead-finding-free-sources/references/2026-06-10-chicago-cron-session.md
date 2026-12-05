# June 10, 2026 — Chicago Cron Session

## Environment State
- SearXNG at 127.0.0.1:8888 is **not SearXNG** — it's a Node.js Express app that returns "OK" on all paths
- Browser tool (navigate) times out on all external URLs
- External HTTPS curl works (e.g., bing.com, example.com)
- PostgreSQL on 127.0.0.1:5432 accepts connections (memory_writer user)
- Docker container running: `deadmlm-android` (Android emulator)

## PG Connection Fix
Bash `export PGPASSWORD` fails due to `!` in `Mem0ry_Wr1t3!2026`. Reliable pattern:

```python
import subprocess, os
os.environ['PGPASSWORD'] = "your-password-here"
r = subprocess.run(['psql', '-h', '127.0.0.1', '-U', 'memory_writer',
                    '-d', 'ecosystem_central', '-t', '-A', '-c', sql],
                   capture_output=True, text=True, timeout=15)
```

## Chicago Lead Inventory
| Metric | Value |
|--------|-------|
| Total | 217 |
| With phone | 216 |
| With email | 6 |
| With both | 6 |
| Status | all 'new' |

### Sources
- `leads_db:chicago_hermes_scout` — 152 leads (phone-verified, 0 emails)
- `leads_db:nutrition hot list` — 59 leads (phone only)
- `leads_db:chicago_ilookbetter` — 5 leads (phone only)
- `meetup` — 1 lead

### Leads With Emails
- Nariza Jones - jones_nariza@yahoo.com
- Eileen Wellman - wellmaneileen@yahoo.com
- Arnold & Ruzzel Policarpio - ar_ruzz@yahoo.com
- Sandra Figueroa - sandra_fig_or@yahoo.com
- Kimberly Garcia - peeps820@yahoo.com
- Jason & Mary Groode - jdgroode@hawaii.rr.com

## What Does NOT Work Here
- **SearXNG JSON API** — port 8888 is a Node.js stub, not SearXNG
- **Browser navigate** — times out on all external URLs
- **Google via curl** — returns captcha page only
- **DuckDuckGo lite/html** — blocked / returns empty
- **Qwant** — JS-rendered, no extractable data
- **Directory sites** (Yelp, IIN, NBHWC, Wellness.com) — JS-blocked or captchas
- **Bing HTML parsing** — all result links wrapped in `/ck/a?` tracking URLs

## What DOES Work
- **Bing RSS** (`format=rss&cc=US`) — returns XML with titles and descriptions, but limited to ~10 generic results per query
- **External HTTPS curl** — works with proper User-Agent
- **Python subprocess to PG** — reliable with `os.environ['PGPASSWORD']`
- **write_file to /tmp** — works for creating .py scripts and .pgpass files

## Key Insight
When all search engines are blocked, pivot to enriching existing phone-number leads rather than hunting for new ones. 216 phone-verified leads with 0 emails is the bottleneck.
