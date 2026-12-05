# That's Them Rate Limiting — Behavior & Mitigation

## Rate Limit Behavior

- **Limit:** HTTP 429 after ~6 requests from a single public IP in a short window
- **Cooldown:** ~1 hour before the IP is unblocked
- **Detection:** Response status 429 OR body contains "too many requests" / "rate limit"
- **Scope:** Per IP address, not per account (no authentication needed)

## Avoidance Strategy

### Single-Instance Safe Rate: 1 request per 60 seconds

At 1 req/min, That's Them never rate-limits. Verified by running 50+ requests without a single 429.

### Multiple-Instance Strategy (Different IPs Only)

If you have two machines with different public IPs (e.g., Alpha on Comcast residential IPv6, Zero on Hostinger VPS IPv6), both can run at 1 req/min simultaneously without conflict. **Do NOT stagger them** — they have different IPs so there's no rate limit to share.

### How to Verify Your Public IP

```bash
curl -s https://ifconfig.me
```

## Data Returned Per Request

That's Them returns structured data via JSON-LD (`<script type="application/ld+json">`) embedded in the HTML page:

| Field | JSON-LD Path | Extraction Reliability |
|---|---|---|
| Email | `Person.email` | Moderate (~5-15% of requests) |
| Phone | `Person.telephone` + FAQ `phone number is...` text | High (~70%) |
| Address | `Person.address.streetAddress` + addressLocality + addressRegion | Moderate (~30%) |
| Relatives | `Person.knows[].name` + FAQ `also known as...` text | Low (~10%) |

### Fallback Extraction When JSON-LD is Empty

If the JSON-LD doesn't contain Person data (common for less-indexed people):

1. **Email:** Regex `[\w.+-]+@[\w-]+\.[\w.]+` on raw HTML, then filter by name proximity (check if first+last name appear within 300 chars of the email match)
2. **Phone:** Regex `phone number is ([^.<"]+)` on raw HTML
3. **Relatives:** Regex `also known as ([^.<]+)` on raw HTML

## Rate Limit Recovery

When 429'd:
1. Log the rate limit (count consecutive occurrences)
2. Sleep for 3600 seconds (1 hour)
3. Retry the same lead
4. If rate-limited again after recovery, increase sleep to 2 hours (backoff)

### Pitfall: Immediate Rate Limit on First Request (2026-06-27)

> Even at 1 req/min, That's Them may return 429 on the very first request. Alpha hit rate limit at 10:01:52 on the first query. This suggests the IP was either:
> - Previously flagged from earlier scraping activity
> - That's Them tightened limits (sub-1-min threshold)
> - Residential IP ranges may be pre-flagged
>
> **Mitigation:** When running fresh, expect immediate 429. Wait the full 60-minute cooldown before declaring the scraper broken. Check Tailscale status to confirm Zero (different IP) can still scrape independently.

## Storing Results

Results go into `people_unified`:

```sql
-- Primary email on the person record
UPDATE people.people SET primary_email = 'found@email.com' WHERE id = $id;

-- Email in normalized table
INSERT INTO people.emails (person_id, email, source, verified) 
VALUES ($id, 'found@email.com', 'thatsthem_slow', false);

-- Phone in normalized table
INSERT INTO people.phones (person_id, phone, source) 
VALUES ($id, '5551234567', 'thatsthem_slow');

-- Relative in personal_connections (connected_name is required, connected_person_id is nullable FK)
INSERT INTO people.personal_connections (person_id, connected_name, connected_person_id, source) 
VALUES ($id, 'Jane Relative', NULL, 'thatsthem_slow');

-- Track in extra_data
UPDATE people.people SET extra_data = COALESCE(extra_data, '{}'::jsonb) || '{"thatsthem_scraped": "2026-06-13T...", "email_found": true}'::jsonb 
WHERE id = $id;
```

## Code Pattern (Python)

```python
def search_thatsthem(first_name, last_name):
    name_key = f"{first_name.lower()}-{last_name.lower()}"
    url = f"https://thatsthem.com/name/{urllib.parse.quote(name_key)}"
    headers = {"User-Agent": "Mozilla/5.0 ..."}
    
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode('utf-8', errors='replace')
    
    if resp.status == 429:
        return {"status": "rate_limited"}
    
    # Parse JSON-LD
    for match in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.DOTALL):
        data = json.loads(match.group(1))
        if data.get("@type") == "Person":
            email = data.get("email", [])
            if isinstance(email, list) and email: email = email[0]
```
