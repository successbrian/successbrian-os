# NPI Registry API — Taxonomy Codes for Got Backup Prospecting

## API Quick Reference

```
Endpoint: https://npiregistry.cms.hhs.gov/api/?version=2.1
Params:   taxonomy_description, state, city, limit, skip, postal_code, enumeration_type
Docs:     https://npiregistry.cms.hhs.gov/api-page
```

## Important: `enumeration_type` Parameter

Some taxonomy queries return ORGANIZATIONS (facility NPIs) by default, not individuals. When results come back with blank names, add `&enumeration_type=NPI-1` to get individual providers only:

| Taxonomy | Default Return | Fix |
|----------|---------------|-----|
| `Social+Worker` | Organizations (blank names) | Add `&enumeration_type=NPI-1` |
| `Counselor` | Organizations (blank names) | Add `&enumeration_type=NPI-1` |
| `Registered+Nurse` | Individuals ✓ | No fix needed |
| `Licensed+Practical+Nurse` | Individuals ✓ | No fix needed |
| `Chiropractor` | Individuals ✓ | No fix needed |
| `Marriage+&+Family+Therapist` | Individuals ✓ | No fix needed |

**Always test a new taxonomy with and without `enumeration_type=NPI-1` on first use.** Cycle #73 confirmed: LPNs work without it, Social Workers and Counselors require it.

## High-Value Taxonomy Descriptions for Got Backup

URL-encode spaces as `+` in query strings.

| Taxonomy Description | URL Param | Priority | Why Got Backup |
|---------------------|-----------|----------|----------------|
| Registered Nurse | `Registered+Nurse` | ⭐⭐⭐ | Most-trusted profession, massive networks, HIPAA data |
| Chiropractor | `Chiropractor` | ⭐⭐⭐ | Solo practitioners, patient X-rays, no IT staff |
| Social Worker | `Social+Worker` | ⭐⭐⭐ | Child welfare cases, HIPAA data, institutional trust |
| Marriage & Family Therapist | `Marriage+&+Family+Therapist` | ⭐⭐⭐ | Client therapy notes, HIPAA, private practice |
| Speech-Language Pathologist | `Speech-Language+Pathologist` | ⭐⭐ | IEP docs, therapy recordings, HIPAA |
| Dentist | `Dentist` | ⭐⭐ | Patient records, X-rays, solo practice |
| Pharmacist | `Pharmacist` | ⭐⭐ | Prescription records, HIPAA |
| Dietitian, Registered | `Dietitian%2C+Registered` | ⭐⭐ | Client meal plans, health data |
| Physical Therapist | `Physical+Therapist` | ⭐⭐ | Patient treatment plans, progress notes |
| Occupational Therapist | `Occupational+Therapist` | ⭐⭐ | Patient eval records, treatment plans |
| Optometrist | `Optometrist` | ⭐ | Patient records, solo practice |
| Podiatrist | `Podiatrist` | ⭐ | Patient records, solo practice |
| Nurse Practitioner | `Nurse+Practitioner` | ⭐⭐⭐ | Independent practice, prescriptive authority |
| Acupuncturist | `Acupuncturist` | ⭐ | Treatment plans, solo practice |
| Clinical Nurse Specialist | `Clinical+Nurse+Specialist` | ⭐⭐ | Advanced practice, hospital networks |
| Certified Nurse Midwife | `Certified+Nurse+Midwife` | ⭐⭐ | Birth records, HIPAA, community trust |
| Counselor | `Counselor` | ⭐⭐ | Mental health, HIPAA, private practice |
| Psychologist | `Psychologist` | ⭐⭐ | Clinical data, private practice |
| Massage Therapist | `Massage+Therapist` | ⭐⭐ | SOAP notes, client records, MLM crossover |

## Chicago Area Codes for Filtering

```python
chi_prefixes = {'312', '773', '708', '847', '630', '224', '872', '331'}
```

- 312 — Downtown/Loop, Rush/UIC medical district
- 773 — City neighborhoods
- 847 — North Shore (Northbrook, Evanston, Skokie)
- 708 — South/southwest suburbs (Olympia Fields, Homewood)
- 630 — West suburbs
- 224 — North Shore overlay
- 872/331 — Newer overlays

## Full Fetch + Parse Script

```python
import json, glob

chi_prefixes = {'312','773','708','847','630','224','872','331'}
all_providers = []
seen = set()

for f in sorted(glob.glob('/tmp/npi_*.json')):
    with open(f) as fh:
        data = json.load(fh)
    if 'results' in data:
        for r in data['results']:
            b = r.get('basic', {})
            name = f"{b.get('first_name','')} {b.get('last_name','')}".strip()
            if not name or name in seen:
                continue
            seen.add(name)
            
            cred = b.get('credential', '')
            addrs = r.get('addresses', [])
            phone = city = state = ''
            for a in addrs:
                if a.get('address_purpose') == 'LOCATION':
                    phone = a.get('telephone_number', '')
                    city = a.get('city', '')
                    state = a.get('state', '')
                    break
            
            area = phone[:3] if phone else ''
            is_chi = area in chi_prefixes and state == 'IL'
            
            all_providers.append({
                'name': name,
                'cred': cred,
                'phone': phone,
                'city': city,
                'state': state,
                'is_chi': is_chi,
                'npi': r.get('number', '')
            })

# Filter for Chicago area
chi_providers = [p for p in all_providers if p['is_chi']]
other = [p for p in all_providers if not p['is_chi']]

print(f'Chicago-area: {len(chi_providers)}')
print(f'Other: {len(other)}')

# Print Chicago providers for lead list insertion
for p in chi_providers:
    spec = f", {p['cred']}" if p['cred'] else ''
    print(f"{p['name']}{spec} | {p['phone']} | {p['city']}, {p['state']}")
```

## JSON Response Structure

```json
{
  "result_count": 10,
  "results": [
    {
      "number": 1234567890,
      "basic": {
        "first_name": "RABIA",
        "last_name": "ALI",
        "credential": "RN",
        "gender": "F"
      },
      "addresses": [
        {
          "address_purpose": "LOCATION",
          "telephone_number": "773-733-1456",
          "city": "CHICAGO",
          "state": "IL"
        },
        {
          "address_purpose": "MAILING",
          "telephone_number": "773-733-1456",
          "city": "CHICAGO",
          "state": "IL"
        }
      ],
      "taxonomies": [
        {
          "code": "163W00000X",
          "desc": "Registered Nurse",
          "primary": true
        }
      ]
    }
  ]
}
```

**Key field navigation:**
- Provider name: `results[].basic.first_name` + `last_name`
- Phone: `results[].addresses[]` where `address_purpose == 'LOCATION'` → `telephone_number`
- Credential: `results[].basic.credential`
- NPI number: `results[].number`
