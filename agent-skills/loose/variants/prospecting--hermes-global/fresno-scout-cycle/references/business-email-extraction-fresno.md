# Email Extraction Techniques for Wellness/Fitness Businesses

When scraping wellness businesses (gyms, yoga studios, chiropractic offices, nutrition clinics), contact pages often use JavaScript forms. These extraction patterns recover emails when direct scraping fails.

## Pattern 1: mailto: Link Extraction
Most reliable for static HTML sites:
```bash
curl -sL --compressed -A "Mozilla/5.0" "https://example.com/contact" | grep -oE 'mailto:[^"]+' | sed 's/mailto://'
```

## Pattern 2: Obfuscated Email in React Hydration
Many small business sites use React/Squarespace/Wix with email in hydration JSON:
```bash
curl -sL --compressed -A "Mozilla/5.0" "https://example.com" | \
  grep -oP '\\"email\\":\\s*\\"[^\\"]+\\"' | sed 's/.*: \\"\\(.*\\)\\"/\\1/'
```

## Pattern 3: Phone Number as Fallback
When email isn't available, extract phone for manual follow-up:
```bash
curl -sL --compressed -A "Mozilla/5.0" "https://example.com" | \
  grep -oP '\\(?([0-9]{3})\\)?([ .-])?([0-9]{3})([ .-])?([0-9]{4})' | head -1
```

## Pattern 4: NPI Registry Direct Contact
Healthcare providers have phone in NPI response:
```python
# NPI API returns addresses in 'addresses' array
for addr in provider.get('addresses', []):
    if addr.get('address_type') == 'LOCATION':
        phone = addr.get('telephone', '')
```

## Fresno-Specific Working URLs (Jul 19, 2026)
These sites successfully yielded contact info:

| Business | Contact Found | Method |
|----------|-------------|--------|
| The Fitness Lounge | 559-290-4979 | Phone in page text |
| Peak Physical Medicine | 559-627-2225 | Phone + JSON-LD address |
| Fresno Family Wellness Group | 559-478-4583 | Phone in contact block |
| Natural Path Fresno | info@naturalpathfresno.com | mailto: link |
| Dr. John Campise | drc@drjohnusa.com | mailto: in footer |

## Common Failures & Workarounds

### Chamber Directories
Most chamber sites (fresnochamber.com, etc.) use JavaScript rendering. No workaround — skip these sources.

### Contact Forms Only
Sites with only "contact us" forms:
- Peak Physical Medicine — form only, no visible email
- Anrig Family Chiropractic — form + false positive on filename
- Workaround: Extract phone, attempt NPI lookup, or use social vetting (holehe) on any email discovered elsewhere

### Squarespace Sites
Look for `Static.SQUARESPACE_CONTEXT` in page source for JSON data extraction.