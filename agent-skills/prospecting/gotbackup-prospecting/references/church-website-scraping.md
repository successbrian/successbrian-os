# Church Website Scraping — Live Email Extraction

Proven technique from Cycle #330: scrape church staff pages directly with curl to extract verified staff emails via mailto links.

## Technique

```bash
# Step 1: Find the staff directory page
# Common URL patterns:
#   /leaders-and-team, /staff, /our-staff, /about/team, /leadership

# Step 2: Extract all emails via mailto links
curl -s -L --max-time 15 \
  -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" \
  "https://CHURCHDOMAIN.org/STAFF-PAGE" \
  | grep -oE '[A-Za-z0-9._%+-]+@CHURCHDOMAIN\.org' | sort -u

# Step 3: Extract names with roles
curl -s -L --max-time 15 \
  -A "Mozilla/5.0" \
  "https://CHURCHDOMAIN.org/STAFF-PAGE" \
  | python3 -c "
import sys, re
html = sys.stdin.read()
html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
text = re.sub(r'<[^>]+>', ' ', html)
text = re.sub(r'\s+', ' ', text).strip()
for line in text.split('.'):
    if '@' in line and any(w in line.lower() for w in ['pastor','director','manager','coordinator']):
        print(line.strip()[:200])
"
```

## Proven Target: CPC Edina

**URL:** `https://www.cpcedina.org/leaders-and-team`
**Yield:** 47 verified @cpcedina.org emails in one scrape
**Roles extracted:** Senior Pastor, Executive Pastor, Director of Care, Pastor of Visitation, Communications, Engagement, Facilities

## Freshness Verification

Before deploying, cross-reference names against the existing leads file:

```bash
for name in "Jonathan Hicks" "Joe McDonald" "Jon Good"; do
  count=$(grep -c "$name" /home/successbrian/gotbackup-agent-output/leads-found.md)
  [ "$count" -gt 0 ] && echo "⚠️ USED: $name ($count)" || echo "✅ FRESH: $name"
done
```

## Why This Works

- Church staff pages are typically simple HTML (no JS rendering needed)
- Most churches use `mailto:` links for staff — grep-able
- Church emails follow predictable patterns (firstname_lastname@ or firstinitiallastname@)
- Staff roles are embedded in surrounding text
- No authentication, no rate limiting, no anti-bot protection

## CPC Edina Goldmine

CPC Edina alone has ~47 staff with verified @cpcedina.org emails across:
- Pastoral team (Senior Pastor, Executive Pastor, Teaching Pastor, Visitation Pastor)
- Care ministry (Director of Care, Care Manager)
- Communications (Director, Coordinators, Managers)
- Engagement (Managers, Coordinators)
- Facilities (Director, Managers)
- Kids, Youth, Missions ministries

This one church can feed multiple Got Backup cycles. Rotate through different role types per cycle to avoid flooding a single organization (max 3-4 per cycle from same church).
