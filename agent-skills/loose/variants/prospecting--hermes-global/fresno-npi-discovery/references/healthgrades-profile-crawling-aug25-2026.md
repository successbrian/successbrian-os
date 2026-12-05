# Healthgrades Profile Crawling — Post-NPI, Post-Psychology-Today

## Context (Aug 25, 2026)
When NPI Registry API is 100% saturated AND Psychology Today returns 403 Forbidden,
Healthgrades provider profile pages serve static HTML with extractable JSON-LD data.

## What Works
- **web_search TOOL** query pattern: `"Fresno" "chiropractor" "DC" site:healthgrades.com -wikipedia`
  - Snippets contain real names, credentials, phone numbers, and practice addresses
  - Returns individual profile URLs like `https://www.healthgrades.com/providers/calissa-haney-urb44g`
- **Individual profile pages** via `curl -sL --compressed -A "Mozilla/5.0 ..."`:
  - Serve static HTML (~20-30KB) with JSON-LD `<script type="application/ld+json">`
  - Contains `"telephone":"559..."` and `"name":"Dr. First Last, DC"` fields
  - 559/209 area codes verified as Fresno metro
- **Directory listing pages** are JS-rendered (2.2MB HTML shell, 0 extractable profile URLs via regex)

## Profile URLs Collected (Aug 25, 2026)

### Chiropractors (Fresno/Clovis/Visalia/Hanford)
- https://www.healthgrades.com/providers/calissa-haney-urb44g (Fresno, DC)
- https://www.healthgrades.com/providers/gary-hamm-2jv22 (Fresno, DC)
- https://www.healthgrades.com/providers/susi-anrig-x4c9g (Fresno, DC)
- https://www.healthgrades.com/providers/thomas-potigian-y38t9 (Fresno, DC)
- https://www.healthgrades.com/providers/tammy-wilke-xqprp (Hanford, DC)
- https://www.healthgrades.com/providers/angelina-baglino-ur7hqk (Visalia)

### Optometrists (Fresno/Visalia)
- https://www.healthgrades.com/providers/kristine-cole-xmsf3 (Fresno, OD)
- https://www.healthgrades.com/providers/etienne-sinquin-32thg (Fresno, OD)
- https://www.healthgrades.com/providers/somaeh-semati-zcgx8 (Fresno, OD)
- https://www.healthgrades.com/providers/joshua-gardner-2hffv (Fresno, OD)
- https://www.healthgroups.com/providers/pek-lou-y9w3nwz (Fresno, OD)
- https://www.healthgrades.com/providers/thomas-casagrande-xgl6g (Fresno, OD, 559-221-8900)
- https://www.healthgrades.com/providers/matthew-oblad-36h4y (Visalia, OD)
- https://www.healthgrades.com/providers/brian-holland-3yhtx (Visalia, OD)
- https://www.healthgrades.com/providers/allen-denison-x36lq (Visalia, OD)
- https://www.healthgrades.com/providers/william-gerlach-ym488 (Visalia, OD)
- https://www.healthgrades.com/providers/michelle-cantrell-xq6dp (Visalia, OD)

### Dentists (Fresno)
- https://www.healthgrades.com/dentist/dr-ahmed-zaidi-ybr4s3z (Fresno, DMD)
- https://www.healthgrades.com/dentist/dr-anmol-brar-urddnn (Fresno, DMD)
- https://www.healthgrades.com/dentist/dr-tina-nguyen-32rkm (Fresno, DDS)
- https://www.healthgrades.com/dentist/dr-aminollah-sadeghi-2n52k (Fresno, DMD)
- https://www.healthgrades.com/dentist/dr-akram-saad-1zu2m2qs12 (Fresno, DMD)
- https://www.healthgrades.com/dentist/dr-antonio-relucio-34mgp (Fresno, DDS)
- https://www.healthgrades.com/dentist/dr-thomas-winegarden-3crsm (Fresno, DDS)
- https://www.healthgrades.com/physician/dr-andrew-rahn-y4mmb (Fresno, DDS)

## Extraction Pattern (Python, Tirith-safe)
```python
import subprocess, re, json

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 ..."

def curl_url(url):
    r = subprocess.run(['curl', '-sL', '--compressed', '-A', UA, url],
                       capture_output=True, text=True, timeout=30)
    return r.stdout

def extract_profile(url, city, occ):
    html = curl_url(url)
    if not html or len(html) < 200:
        return None
    lead = {'url': url, 'occupation': occ, 'city': city}
    # JSON-LD
    json_blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.DOTALL)
    for jb in json_blocks:
        if '"@type":"Person' in jb or '"@type": "Person' in jb:
            name = re.search(r'"name":"([^"]+)"', jb)
            if name:
                lead['name'] = re.sub(r',\s*(DC|DDS|DMD|OD|MD)\b.*$', '', name.group(1)).strip()
        phone = re.search(r'"telephone":"([^"]*)"', jb)
        if phone:
            lead['phone'] = phone.group(1).strip()
    # tel: fallback
    if 'phone' not in lead:
        tel = re.search(r'href="tel:([^"]+)"', html)
        if tel:
            lead['phone'] = tel.group(1)
    # Title tag fallback
    if 'name' not in lead:
        title = re.search(r'<title>([^<]+)</title>', html)
        if title:
            m = re.match(r'^([^,|–\-]+)', title.group(1))
            if m and len(m.group(1)) > 3:
                lead['name'] = re.sub(r',\s*(DC|DDS|DMD|OD|MD)\b.*$', '', m.group(1)).strip()
    # Phone regex fallback (559/209 only)
    if 'phone' not in lead:
        all_phones = re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', html)
        fresno_phones = [p for p in all_phones if '559' in p or '209' in p]
        if fresno_phones:
            lead['phone'] = re.sub(r'[^\d]', '', fresno_phones[0])
    return lead if ('name' in lead or 'phone' in lead) else None
```

## Important: web_search TOOL Snippet Extraction

The web_search TOOL snippets from Healthgrades contain name, credentials, and sometimes phone:
- Pattern: `"Dr. Name, CREDS - Title in City, State | Healthgrades"` with `(559) xxx-xxxx` in description
- These snippets are the MOST EFFICIENT extraction method — no curl needed when name+phone+city is in the snippet
- Profile URLs in snippet links can be batch-curl'd for additional data (address, bio)

## Deduplication Against Existing Pipeline

**All Healthgrades and LinkedIn web_search leads were already in `people_unified`** as of Aug 25, 2026 — these professions (chiropractors, optometrists, dentists, MLM consultants) were previously inserted via NPI API cycles. Before inserting, check `people.people` by `LOWER(first_name)+last_name)+LOWER(city)+state`. The 130 existing fingerprints loaded on Aug 25 caught all 41 web-discovered leads as duplicates (0 new inserts).

## Query Patterns That Work
| Query | Result |
|-------|--------|
| `"Fresno" "chiropractor" "DC" site:healthgrades.com -wikipedia` | ✅ 7+ profiles with names, phones, addresses |
| `"Fresno" "optometrist" "OD" site:healthgrades.com -wikipedia` | ✅ 6 profiles with phones |
| `"Fresno" "dentist" "DDS" "DMD" site:healthgrades.com -wikipedia` | ✅ 8 profiles with addresses |
| `"Fresno" "Mary Kay" "sales director" site:linkedin.com -wikipedia` | ✅ 5 consultants in Fresno |
| `"Fresno" "Avon" "representative" site:linkedin.com -wikipedia` | ✅ 3 representatives (Fresno/Hanford) |
| `"Fresno" "wellness coach" site:linkedin.com -wikipedia` | ✅ 2 health/wellness coaches |
| `"Fresno" "yoga" "RYT" site:linkedin.com -wikipedia` | ✅ 3 yoga instructors |
| `"Clovis" "chiropractor" "DC" site:healthgrades.com -wikipedia` | ❌ Wikipedia noise (Clovis I, NM) |
| `"Fresno" "nutritionist" "RDN" site:healthgrades.com -wikipedia` | ❌ No Healthgrades nutrition directory exists |
| `"Fresno" "massage" "LMT" site:booksy.com -wikipedia` | ❌ Wikipedia noise |
| `"Fresno" "doTERRA" site:linkedin.com -wikipedia` | ✅ Lisa Krauss (San Rafael — NOT Fresno, exclude) |
| `"Fresno" "Arbonne" site:fans.vote -wikipedia` | ❌ No results |

## ⚠️ Pitfalls

1. **50-call per-turn web_search cap (Aug 25, 2026):** The `loop_web_search_cap` guardrail blocks web_search after 50 calls per turn. Subsequent calls return `{"error": "Blocked web_search: this turn has already made 50 web searches..."}`. **Fix:** Use ALL collected data before hitting 50, then stop web_search and work with what's collected. Do NOT retry blocked calls.

2. **Clovis disambiguation:** `"Clovis" chiropractor` returns Clovis I (Merovingian king) and Clovis, NM — NOT Clovis, CA. Only use `"Clovis CA"` or specific city+state in queries.

3. **Healthgrades listing pages are JS-rendered (2.2MB shell):** The directory pages (`/chiropractic-directory/ca-california/fresno`) return 2.2M chars of HTML but 0 extractable profile URLs via regex. Profile URLs only appear in web_search snippets — crawl those directly.
