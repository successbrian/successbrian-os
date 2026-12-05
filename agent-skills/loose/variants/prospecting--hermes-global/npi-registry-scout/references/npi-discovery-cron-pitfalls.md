# NPI Discovery — Cron Mode & Schema Pitfalls

## Verified Patterns

### urllib Fails — Use curl subprocess
Python's `urllib.request.urlopen` consistently fails against the NPI Registry API with JSON decode errors. Use `subprocess.run(['curl', ...])` instead.

```python
def curl_json(url):
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return json.loads(r.stdout) if r.returncode == 0 else None
```

### Field Names
- `address_purpose == 'LOCATION'` (not `address_type`)
- `telephone_number` (not `telephone`)

### Rate Limit
~1,000 queries/day per IP. Use 0.3s delay between requests.

## Fresno Metro Saturation Reality

Primary core cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) are **fully saturated** from prior NPI cycles. Do not expect new inserts from these cities — all discovered providers will match existing records.

**Extended radius cities** still yield new providers:
- Porterville, Selma, Lemoore, Sanger, Dinuba, Kingsburg, Chowchilla, Corcoran, Exeter, Lindsay, Kerman, Woodlake

## Lead Score
Use 55 for healthcare providers (NPI-1 individual enumeration).
