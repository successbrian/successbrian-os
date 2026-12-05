# NPI API Field Mapping

## Endpoint
```
https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=chiropractor&limit=200&enumeration_type=NPI-1
```

## Critical Field Name Fix (Jul 20, 2026)

Older scout scripts use incorrect field names that return empty values.

### Wrong Field Names
```python
addr.get('address_type')        # ❌ Does not exist - returns None
addr.get('telephone')           # ❌ Does not exist - returns None
```

### Correct Field Names
```python
addr.get('address_purpose')     # ✅ Use this - value is 'LOCATION' for practice addresses
addr.get('telephone_number')    # ✅ Use this - returns actual phone number
```

## Why urllib Fails

Python's `urllib.request.urlopen` consistently fails against the NPI API with:
```
Expecting value: line 1 column 1 (char 0)
```

Even with proper User-Agent and compressed headers, the API returns clean JSON to `curl` but garbled/non-JSON to urllib.

### Fix: Use curl via subprocess
```python
import subprocess, json

def curl_json(url):
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except:
        return None
```

## Rate Limits
- ~1,000 queries/day per IP
- Use 0.3-0.5s delay between requests
- `limit=200` is the maximum per page
- Use `skip` parameter for pagination if needed

## Verified Taxonomies
High-yield wellness categories for Fresno metro:
- `chiropractor`, `dietitian`, `nutritionist`, `massage therapist`, `acupuncturist`
- `physical therapist`, `occupational therapist`
- `nurse practitioner`, `registered nurse`, `licensed practical nurse`
- `psychologist`, `social worker`, `midwife`
- `pharmacist`, `optometrist`

## Response Structure
```json
{
  "version": "2.1",
  "result_count": 147,
  "results": [
    {
      "basic": {
        "first_name": "John",
        "last_name": "Smith",
        "credential": "DC"
      },
      "addresses": [
        {
          "address_purpose": "LOCATION",
          "telephone_number": "559-123-4567",
          "city": "FRESNO",
          "state": "CA"
        }
      ],
      "taxonomies": [
        {
          "taxonomy_description": "Chiropractor"
        }
      ]
    }
  ]
}
```

## Common Errors
| Error | Cause | Fix |
|-------|-------|-----|
| `Expecting value: line 1 column 1` | Using urllib instead of curl | Use subprocess + curl |
| Empty `telephone` field | Using `telephone` instead of `telephone_number` | Use correct field name |
| Empty `address_type` field | Using `address_type` instead of `address_purpose` | Use correct field name |
| 429 Too Many Requests | Exceeded 1000 queries/day | Add delays, batch across days |
