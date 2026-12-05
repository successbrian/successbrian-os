# NPI API Parse Pattern — Verified Cycle #74

## Correct JSON field names

The NPI API response uses these field names (case-sensitive):

| Field | Path | Notes |
|-------|------|-------|
| `address_purpose` | `addresses[].address_purpose` | **NOT** `purpose` — use `address_purpose == 'LOCATION'` |
| `telephone_number` | `addresses[].telephone_number` | Present on both LOCATION and MAILING addresses |
| `enumeration_type` | root `enumeration_type` | `NPI-1` = individual, `NPI-2` = organization |
| `first_name` / `last_name` | `basic.first_name`, `basic.last_name` | Blank for NPI-2 orgs |
| `organization_name` | `basic.organization_name` | Only present for NPI-2 orgs |

## Working parse script (terminal-safe)

```bash
python3 -c "
import json
with open('/tmp/npi_results.json') as f:
    data = json.load(f)
for r in data.get('results', []):
    b = r.get('basic', {})
    fname = b.get('first_name', '')
    lname = b.get('last_name', '')
    if not fname and not lname:
        org = b.get('organization_name', 'ORG')
        print(f'[ORG] {org} — SKIP')
        continue
    name = f'{fname} {lname}'
    phone = 'N/A'
    for a in r.get('addresses', []):
        if a.get('address_purpose') == 'LOCATION' and a.get('telephone_number'):
            phone = a['telephone_number']
            break
    if phone == 'N/A':
        for a in r.get('addresses', []):
            if a.get('telephone_number'):
                phone = a['telephone_number']
                break
    npi = r.get('number', 'N/A')
    enum = r.get('enumeration_type', '')
    print(f'{name} | Phone: {phone} | NPI: {npi} | Type: {enum}')
"
```

## Social Worker targeting: last-name search pattern

When `taxonomy_description=Social+Worker&city=Chicago` returns orgs (NPI-2), use targeted last-name searches:

```bash
# Search by last name — returns individuals
curl -s "https://npiregistry.cms.hhs.gov/api/?version=2.1&last_name=Acevedo&taxonomy_description=Social+Worker&state=IL&limit=10"

# Also works: enumeration_type filter on bulk query
curl -s "https://npiregistry.cms.hhs.gov/api/?version=2.1&taxonomy_description=Social+Worker&state=IL&enumeration_type=NPI-1&limit=10&skip=30"
```

## SW query result locations may differ from Chicago

When searching by SW last name without city filter, results can come from anywhere. The Cycle #74 batch found:
- Martin Acevedo: Chicago IL (773)
- Francisco Adame: Springfield IL (773) AND El Paso TX — **two different providers, same name**
- Claire Adams: Chicago IL (775 — Nevada area code, relocated clinician)
- Millicent Adadevoh: Frisco TX (972) — first Texas SW
- Angela Adams: Louisville KY (502) — first Kentucky SW

This geographic spread is actually a FEATURE — it opens new states. Don't filter strictly to Chicago for SWs.

## Dedup: bold-name grep pattern

To distinguish actual lead entries from strategy-section mentions:

```bash
# Actual lead entries use **bold** names — strategy mentions don't
grep -n "\*\*.*LASTNAME.*\*\*" leads-found.md

# If this returns 0 results, the name is fresh (only mentioned in strategy)
# If it returns results, check the context — it may be an existing lead
```
