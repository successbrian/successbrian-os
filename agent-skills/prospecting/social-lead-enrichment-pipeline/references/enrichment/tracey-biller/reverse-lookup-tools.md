# Reverse Lookup Tools — Name → Email for Phone-Only Leads

## That's Them (thatsthem.com)

**Type:** curl-accessible people search. No Cloudflare, no API key.
**URL format:** `https://thatsthem.com/name/{first-last}`
**Returns:** JSON-LD Person objects with phone, address, relatives. Emails occasionally.
**Success rate:** ~5-15% email find rate
**Rate limits:** HTTP 429 Too Many Requests after ~6 requests from a single IP. Cooldown ~1 hour. Not viable for bulk — single-priority-lookup only.
**Headers:** Standard browser UA needed. No cookies required.

### Parsing strategy:
```python
# Extract JSON-LD script tags
for match in re.finditer(
    r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
    html, re.DOTALL
):
    data = json.loads(match.group(1))
    if data.get("@type") == "Person":
        # email can be string or list
        email = data.get("email", "")
        phone = data.get("telephone", "")
        address = data.get("address", {})
```

### Fallback email extraction:
If JSON-LD has no email, scan full HTML for email regex patterns and check if the surrounding text contains matching first/last name.

## Spokeo (spokeo.com)

**Type:** curl-accessible people search. No Cloudflare.
**URL format:** `https://www.spokeo.com/{first-last}`
**Returns:** FAQ JSON-LD with phone numbers in `acceptedAnswer` text.
**Success rate:** ~10% for phone, lower for email
**Rate limits:** Similar to That's Them — HTTP 429 after ~6 requests from a single IP.
**Headers:** Standard browser UA. Detect captcha pages by scanning for 'captcha' in response.

### Parsing:
```python
# Phone from FAQ text
phones = re.findall(r'phone number is ([^.<\"]+)', html)
# Count Person profiles
for match in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.DOTALL):
    data = json.loads(match.group(1))
    if data.get("@type") == "Person":
        profiles_count += 1
```

## When to use each

| **Situation** | **Tool** | **Why** |
|---|---|---|
| Name known, need any contact info | That's Them first | Simpler, less parsing needed |
| That's Them returned 404 or 429 | Spokeo fallback | Different data sources |
| Need phone verification | Either | Both return phones |
| Need email specifically | That's Them | Slightly better email yield, but rate-limited |
| Bulk batch (50+ leads) | Neither — use MSV pipeline instead | Both tools rate-limit; MSV taps Gamma fleet

## Known limitations

- Both tools return data from public records — many people simply don't have public email records
- That's Them 404 means no record found for that name. Don't retry.
- **That's Them rate limits: HTTP 429 after ~6 requests from a single IP.** This makes it unusable for bulk (>50) without proxy rotation. For batch processing, invest in the Gamma MSV pipeline instead.
- Spokeo sometimes shows captcha pages. When detected, skip that lead and move on.
- Neither tool provides social media handles or bios — that's what maigret and SearXNG are for.
- **MSV (Gamma scraper fleet) is the preferred bulk solution** for name → email lookup. It has IP rotation and no per-request rate limits. Prioritize MSV queue over That's Them/Spokeo for batches over 10 leads.
