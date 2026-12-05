# Fresno Web-Search-Based Lead Extraction (Aug 22, 2026)

## Key Finding: `web_search` TOOL Works in Cron Mode

The `web_search` TOOL (Hermes-provided, DuckDuckGo backend) **works in cron mode** and returns real search result snippets with names, titles, locations, and phone numbers. This is NOT the same as:
- SearXNG (`http://100.118.196.66:8888`) — BLOCKED by Tirith security scanner
- Direct `curl` on DuckDuckGo — timeouts in cron mode
- `web_extract` tool — backend (firecrawl/tavily) not configured

The TOOL returns ~4,000-char result snippets that contain usable lead data.

## Step-by-Step Technique

### Step 1: web_search TOOL for URL/snippet discovery

Use targeted queries with location + profession + keyword:

```
"Fresno California" nutritionist contact
"Fresno California" massage therapist
"Fresno California" chiropractor clinic doctor
"Fresno Clovis California" health coach
"Fresno California" Arbonne OR "Norwex" OR "doTERRA" consultant
```

**Filter results** before visiting URLs (skip Wikipedia, YouTube, TripAdvisor, national directories).

### Step 2: curl target pages with proper headers

```python
def curl_url(url, timeout=15):
    r = subprocess.run(
        ["curl", "-sL", "--max-time", str(timeout), "-A",
         "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
         "--compressed", url],
        capture_output=True, text=True, timeout=timeout+5
    )
    if r.returncode == 0 and len(r.stdout) > 200:
        return r.stdout
    return None
```

### Step 3: Extract from search result snippets (no page visit needed)

Names, titles, and locations can be read directly from web_search result `description` fields:

```
Title: "Jana Mowrer - Registered Dietitian Nutritionist at HealthWins with Jana | HealthProfs.com"
Description: "Jana Mowrer, MPH, RDN, CDCES - Nutritionist/Dietitian in Fresno, CA 93711. (559) 526-1781"
```

### Step 4: Extract from page HTML

```python
import re

# Names from h2/h3/h4 headings and JSON-LD
names = set()
for tag in ['h2', 'h3', 'h4']:
    for m in re.findall(rf'<{tag}[^>]*>(.*?)</{tag}>', html, re.I):
        clean = re.sub(r'<[^>]+>', '', m).strip()
        if re.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+)', clean) and len(clean) < 60:
            names.add(clean)

# Emails from mailto: links and text
emails = set(re.findall(r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', html, re.I))
emails.update(re.findall(r'\b([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b', html))

# Fresno-area phones (559 area code)
phones = set(re.findall(r'\b559[-.]?\d{3}[-.]?\d{4}\b', html))
```

## High-Yield Sites (Static HTML, Works in Cron)

| Site | Found | Data Extracted |
|------|-------|---------------|
| **Blue Moon Yoga** (`bluemoonyogastudios.com/meet-the-team/`) | 55 yoga instructors | Names from HTML headings, static WordPress page |
| **Bark.com** (`/massage-therapy/california/fresno/`) | 2+ therapists | Names from search snippet, phone from page |
| **HealthProfs.com** (professional directory) | RDNs, nutritionists | Full names, credentials, phone, address, URL |
| **massagetherapyfresno.com** (`/about-us`) | Business contact | Email (amkryukov@gmail.com), phone (559) 425-9737 |
| **Judy's Book** (`/cities/fresno-ca/Chiropractor`) | Chiropractors | Names, addresses, from search snippets |

## MLM Company Locators — ALL BLOCKED (Aug 22, 2026)

| Company | URL Pattern | Result |
|---------|-------------|--------|
| Arbonne | `arbonne.com/find-a-consultant?zip=93706` | 403 Access Denied |
| doTERRA | `doterra.com/.../find-a-wellness-consultant` | 404, JS-rendered |
| Scentsy | `scentsy.com/Find_a_Distributor?zip=...` | URL pattern wrong (404) |
| Norwex | `norwex.com/find-a-consultant?zip=...` | JS-rendered (13KB shell) |
| Avon | `avon.com/find-a-representative?zip=...` | 404 |
| Mary Kay | `marykay.com/find-a-consultant?zip=...` | JS-rendered (195KB shell) |
| Younique | `younique.org/find-a-presenter` | Connection error |
| Paparazzi | `paparazzijewelry.net/find-a-consultant` | Connection error |
| Tupperware | `tupperware.com/find-a-consultant` | Connection error |

**Do NOT attempt MLM company locators in cron mode.** Use `web_search` TOOL for URL discovery instead.

## Insert Pattern (people_unified)

```python
# Use memory_writer role with TCP for people_unified access
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
cmd = ['psql', '-h', '127.0.0.1', '-U', 'memory_writer', '-d', 'people_unified', '-t', '-A', '-q', '-c', sql]

# ⚠️ Pitfall: psql -tA -q with INSERT...RETURNING returns BOTH the id AND "INSERT 0 1"
# Result is "250995166\nINSERT 0 1" — NOT all digits, breaks .isdigit() check
# Fix: strip lines starting with INSERT/UPDATE/DELETE from pg() return
def pg(sql):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
    lines = [l.strip() for l in r.stdout.strip().split('\n') if l.strip()]
    data_lines = [l for l in lines if not l.startswith(("INSERT","UPDATE","DELETE","ERROR"))]
    return data_lines[0] if data_lines else (lines[0] if lines else "")
```

## Aug 22, 2026 Cycle Results

- **61 new leads inserted** into `people_unified.people` (source=`atlanta_search`)
- **All 61 linked** to `oliabo_atlanta` pipeline (entry_method=`web_search_discovery`, status=`suspect`)
- **Breakdown:** 55 Blue Moon Yoga instructors + 6 individual wellness professionals
- **Contact data:** 9 with phone, 1 with email (amkryukov@gmail.com), 51 names only
- **Report:** Saved to `lead_scraper.agent_reports` + A2A hub (`sent: true, delivery: queue`)