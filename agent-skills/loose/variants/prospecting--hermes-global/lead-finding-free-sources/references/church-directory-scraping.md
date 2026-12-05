# Church Directory Scraping (June 12, 2026)

## CLC Lutheran Church Directory

**URL:** `https://clclutheran.org/directory-of-churches/directory/`
**Size:** ~749KB HTML page with 280+ individual entries

**Structure:** Page split by "Return to Top" <hr> dividers. Each block contains:
- Person name in `<a>` link
- Address with city, state
- Email address in `mailto:` link
- Optional phone, website, role

**Extraction pattern (Python):**
```python
blocks = html.split('Return to Top')
for block in blocks:
    # Extract name
    m = re.search(r'>([A-Z][a-z]+ [A-Z][a-z]+(?: [A-Z][a-z]+)?)</a>', block)
    name = m.group(1) if m else ""
    if not name or any(x in name.lower() for x in ['download','return','directory']):
        continue
    # Check for MN
    is_mn = 'MN' in block or 'Minnesota' in block
    # Extract email
    m = re.search(r'[\w.+-]+@[\w-]+\.[\w.-]+', block)
    email = m.group(0) if m else ""
```

**Results:** 28 pastors loaded in first pass. Many more entries with emails from outside MN.

## US Churches Directory

**URL:** `https://www.usachurches.org/search/mn/`
**Structure:** HTML page listing ~21 church pages. Each church page URL: `/church/{name-slug}.htm`
**Limitation:** Church pages contain service times and descriptions but NOT pastor names (names are in images/JS).

## Best Practices
- CLC Lutheran directory is the BEST source — real names + emails + locations
- US Churches gives church names but no pastor contact data
- Always check for downloadable directory files (`?ddownload=` in URL)
- Rate limit: 0.5-1.0s between requests (be respectful to church websites)
- Tag with `source='church_clergy_mn'` or `source='church_pastor_mn'` for city-specific filtering
