# NPI Saturation Spot-Check Pattern

**Purpose:** Fast verification that NPI Registry API is saturated for a metro area without running full crawl.

**Context:** Full NPI crawl (6 cities × 10+ taxonomies × 200 limit) takes 10+ minutes and 600+ API calls. Spot-check takes ~2 minutes.

## Pattern

```python
import subprocess, json, time, urllib.parse

NPI_API = "https://npiregistry.cms.hhs.gov/api/"
SPOT_CITIES = ["fresno", "clovis", "madera"]
SPOT_TAXONOMIES = ["chiropractor", "nutritionist", "massage therapist"]

tested = existing = new = 0

for city in SPOT_CITIES:
    for tax in SPOT_TAXONOMIES:
        tax_enc = urllib.parse.quote(tax)
        url = f"{NPI_API}?version=2.1&state=CA&city={city}&taxonomy_description={tax_enc}&limit=200&enumeration_type=NPI-1"
        r = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url],
                           capture_output=True, text=True, timeout=15)
        if not r.stdout.strip().startswith('{'):
            continue
        data = json.loads(r.stdout)
        for prov in data.get("results", []):
            npi = str(prov.get("number", ""))
            basic = prov.get("basic", {}) or {}
            first = (basic.get("first_name") or "").strip()
            last = (basic.get("last_name") or "").strip()
            if not first or not last or not npi:
                continue
            tested += 1
            # Name-based dedup (indexes: idx_people_name_lower, idx_people_city_lower)
            safe_first = first.replace("'", "''")
            safe_last = last.replace("'", "''")
            exists = pg(f"SELECT COUNT(*) FROM people.people WHERE LOWER(first_name)='{safe_first.lower()}' AND LOWER(last_name)='{safe_last.lower()}' AND state='CA' AND LOWER(city) IN ('fresno','clovis','madera','visalia','tulare','hanford') LIMIT 1;")
            if int(exists or 0) > 0:
                existing += 1
            else:
                new += 1
        time.sleep(0.15)

# If tested == existing → 100% saturated
print(f"Tested: {tested}, Existing: {existing}, New: {new}")
print(f"Saturation: {100*existing/max(1,tested):.1f}%")
```

## Verification Results (Aug 29, 2026)

| Metric | Value |
|--------|-------|
| Cities tested | 3 (Fresno, Clovis, Madera) |
| Taxonomies tested | 3 (chiropractor, nutritionist, massage therapist) |
| Providers fetched | 286 |
| Existing in DB | 286 |
| New candidates | 0 |
| **Saturation** | **100%** |

## Why This Works

1. **Small sample, high confidence** — 3×3 = 9 API calls covering highest-volume taxonomies in largest cities
2. **Name-based dedup** — Uses existing PostgreSQL indexes (`idx_people_name_lower`, `idx_people_city_lower`)
3. **No NPI dependency** — Checks by name, not NPI field (some existing records lack NPI in extra_data)
4. **Fast** — ~2 minutes vs 10+ minutes for full crawl

## When to Use

- Before any NPI crawl to avoid wasted effort
- After pipeline maturity signals suggest saturation
- As daily/weekly health check in cron mode

## Pitfalls

- **Don't use NPI field for dedup** — Many existing records lack NPI in extra_data
- **Use LIMIT 1** — Name query returns COUNT, not full rows
- **Source-filter not needed** — Name+city+state is sufficient unique key