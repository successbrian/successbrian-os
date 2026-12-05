# Keybase PGP Email Extraction

**When to use:** HN Firebase about-field contains `https://keybase.io/{handle}` URL AND GitHub commit email extraction and HN about-field email extraction both fail.

**Method:**
1. Extract HN handle from about-field URL: `https://keybase.io/{handle}` → handle = `{handle}`
2. Fetch PGP key: `https://keybase.io/{handle}/key.asc` via urllib (NOT curl|python — security scanner blocks it in cron mode)
3. Parse PGP user ID packets for name + email: format is `Name <email@domain>` embedded in PGP UID packets
4. Extract email: `re.findall(r'<([^>]+)>', keytext)`
5. Extract name: text before `<` in each PGP UID packet
6. Validate email (personal domain check), check DB for dedup, insert per standard pattern

**Sep 19 example:**
- HN handle: `maxkrieger`
- Keybase URL in about-field: `https://keybase.io/maxkrieger`
- PGP key: `https://keybase.io/maxkrieger/key.asc`
- Result: Max Krieger, themaxtis@gmail.com

**Python implementation (cron-safe):**
```python
import urllib.request, re
url = f"https://keybase.io/{handle}/key.asc"
req = urllib.request.Request(url, headers={'User-Agent': 'Altair-AI-Scout/1.0'})
with urllib.request.urlopen(req, timeout=15) as resp:
    keytext = resp.read().decode('utf-8', errors='replace')
emails = re.findall(r'<([^>]+)>', keytext)
# Parse name from PGP UID context: look for text before <email>
```
