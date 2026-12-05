# That's Them Slow Scraper — curl-Based, Rate-Limited Enrichment

Deployed June 13, 2026. A single-threaded 1 req/min curl-based daemon for phone-to-email/phone/address/relative enrichment. Completely different pattern from the Playwright-based MSV scrapers — this one is **serial, slow, and relies on raw curl + JSON-LD parsing**.

## Why a Daemon (Not Kanban)

That's Them HTTP 429s after ~6 consecutive requests from the same IP. Cooldown is ~1 hour. Kanban workerbees fail after 6/50 and the task completes with partial results. The daemon pattern guarantees exactly 1 req/min indefinitely.

**Detection rule:** If a kanban task completes with "X out of Y succeeded, rest hit rate limit" and the remaining work is the same type — deploy a daemon instead.

## Rate Limits

| Threshold | Behaviour | Recovery |
|-----------|-----------|----------|
| ~6 requests | HTTP 429 | ~1 hour cooldown |
| 1 req/min | No limit (tested sustained) | N/A — use this |

## Data Extraction

That's Them returns structured person data in two places on each result page:

### JSON-LD (Schema.org Person)

```
<script type="application/ld+json">
{
  "@type": "Person",
  "name": "John Smith",
  "email": "john@example.com",
  "telephone": "(555) 123-4567",
  "address": {"@type": "PostalAddress", "streetAddress": "123 Main St", "addressLocality": "Anytown", "addressRegion": "MN"},
  "knows": [{"@type": "Person", "name": "Jane Doe"}, {"@type": "Person", "name": "Bob Smith"}]
}
</script>
```

Extract with:
```python
import json, re
match = re.search(r'<script type="application/ld\\+json">(.*?)</script>', html, re.DOTALL)
if match:
    data = json.loads(match.group(1))
    email = data.get('email', '')
    phone_jsld = data.get('telephone', '')
    address = data.get('address', {}).get('streetAddress', '')
    city = data.get('address', {}).get('addressLocality', '')
    state = data.get('address', {}).get('addressRegion', '')
    relatives = data.get('knows', [])
```

### FAQ Section Fallback (Phone)

When JSON-LD telephone is missing, scrape the FAQ section for phone. Pattern:

```python
phone_faq = ''
faq_match = re.search(r'<div[^>]*class="[^"]*faq[^"]*"[^>]*>.*?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', html, re.DOTALL | re.IGNORECASE)
if faq_match:
    phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', faq_match.group(0))
    if phone_match:
        phone_faq = phone_match.group(0)
```

Use `phone_jsld or phone_faq or ''` — prefer JSON-LD, fall back to FAQ.

## Write Pattern (people_unified)

| Data | Table | How |
|------|-------|-----|
| Email | `people.people.primary_email` | UPDATE person by id |
| Phone | `people.phones` | INSERT (person_id, phone, source='thatsthem_slow') |
| Address | `people.people.extra_data` | JSONB merge: `extra_data || '{"thatsthem_scraped": true, "address": "...", "city": "...", "state": "..."}'` |
| Relatives | `people.personal_connections` | INSERT per relative; connected_person_id=NULL unless matched |
| Result | `people.people.extra_data` | Set `thatsthem_result: 'found'/'not_found'/'error'` |
| Timestamp | `people.people.extra_data` | Set `thatsthem_date` for tracking |

### Personal Connections: connected_person_id

CRITICAL BUG FIX (Jun 13, 2026): The FK constraint on `connected_person_id` requires a valid `people.people(id)` or NULL. Zero (0) causes FK violation.

```python
# WRONG — FK violation
cur.execute("INSERT INTO personal_connections (person_id, connected_person_id, source) VALUES (%s, 0, 'thatsthem_slow')", [pid])

# RIGHT — use NULL
cur.execute("INSERT INTO personal_connections (person_id, connected_name, connected_person_id, source) VALUES (%s, %s, NULL, 'thatsthem_slow')", [pid, relative_name])
```

If you want to look up the relative:
```python
cur.execute("SELECT id FROM people.people WHERE LOWER(TRIM(first_name || ' ' || last_name)) = LOWER(%s) LIMIT 1", [relative_name])
match = cur.fetchone()
connected_pid = match[0] if match else None
```

## Daemon Lifecycle

### Code Structure

```python
import time
import requests
from datetime import datetime

DB_DSN = "host=/var/run/postgresql dbname=people_unified user=successbrian"
RATE_LIMIT_SECONDS = 60  # 1 req/min
LAST_REQUEST_FILE = "/tmp/thatsthem_last_request.txt"

def main_loop():
    while True:
        person = claim_person()  # SELECT ... FOR UPDATE SKIP LOCKED
        if not person:
            time.sleep(10)
            continue
        
        result = lookup_person(person)
        write_result(person['id'], result)
        wait_for_rate_limit()

def wait_for_rate_limit():
    """Ensure at least RATE_LIMIT_SECONDS between requests."""
    now = time.time()
    if os.path.exists(LAST_REQUEST_FILE):
        last = float(open(LAST_REQUEST_FILE).read().strip())
        elapsed = now - last
        if elapsed < RATE_LIMIT_SECONDS:
            time.sleep(RATE_LIMIT_SECONDS - elapsed)
    open(LAST_REQUEST_FILE, 'w').write(str(time.time()))
```

Use `--immediate` flag to skip the initial cooldown wait on first start.

### Deployment

**Alpha:**
```bash
nohup python3 thatsthem_slow_scraper.py > /tmp/thatsthem_alpha.log 2>&1 &
```

**Zero:** SCP the script, patch DB_DSN to Tailscale IP, patch DAEMON_NAME, then nohup.

Both machines use `--immediate` mode — different public IPs (Alpha: Comcast, Zero: Hostinger VPS), no stagger needed.

### Watchdog Cron

Hourly check to restart if daemon died:

```cron
0 * * * * pgrep -f "thatsthem_slow_scraper" || nohup python3 /path/to/thatsthem_slow_scraper.py > /tmp/thatsthem.log 2>&1 &
```

On Alpha: use Hermes cron. On Zero: use system crontab (no Hermes installed).

### Detecting Active Processes

```bash
ps aux | grep thatsthem
# Or check for active DB queries:
psql -U successbrian -d people_unified -c "SELECT query_start, query FROM pg_stat_activity WHERE query LIKE '%thatsthem%' AND state = 'active';"
```

## Data Scale

- **11,476 phone-only leads** across tracey_biller sources at 1 req/min = ~191 hours total (~8 days)
- Starting point: oldest phone-only leads with no `thatsthem_scraped` flag in extra_data
- After deploying on Alpha + Zero (different IPs): 2 req/min total = ~96 hours (~4 days)

## Known Issues

- **primary_email already set:** If `people.people.primary_email` is already populated (e.g., from MSV), skip the person — That's Them is for phone-only leads.
- **No email found:** Still write phone/address/relatives if available; set thatsthem_result='found' without primary_email.
- **HTTP 429 recovery:** The daemon automatically pauses for 1 hour on 429, then resumes. No manual intervention needed.

## Debug Commands

```bash
# Check cooldown status
cat /tmp/thatsthem_last_request.txt 2>/dev/null; date +%s

# Check progress in DB
psql -U successbrian -d people_unified -c "
  SELECT thatsthem_result, COUNT(*) 
  FROM people.people 
  WHERE extra_data->>'thatsthem_scraped' = 'true' 
  GROUP BY thatsthem_result;
"

# Check recent results
psql -U successbrian -d people_unified -c "
  SELECT id, first_name, last_name, 
         extra_data->>'thatsthem_result' as result,
         extra_data->>'thatsthem_date' as scraped_at
  FROM people.people 
  WHERE extra_data->>'thatsthem_scraped' = 'true'
  ORDER BY id DESC LIMIT 20;
"
```
