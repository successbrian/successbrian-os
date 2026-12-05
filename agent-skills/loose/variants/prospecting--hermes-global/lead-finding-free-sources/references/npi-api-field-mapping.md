# NPI Registry API Verification (Jul 20, 2026)

## Quick Test Command
```bash
curl -sL --compressed \
  -A 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36' \
  'https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=physician&limit=1'
```

## Response Field Mapping
| Field Needed | Path in JSON | Correct Key |
|--------------|--------------|-------------|
| Phone | addresses[LOCATION].telephone_number | `telephone_number` (NOT `telephone`) |
| City | addresses[LOCATION].city | `city` |
| State | addresses[LOCATION].state | `state` |
| Name | basic.first_name, basic.last_name | `first_name`, `last_name` |

## Common Script Fix
```python
# WRONG
phone = addr.get('telephone', '')

# CORRECT
phone = addr.get('telephone_number', '')
```

## Verification
If phone extraction returns empty strings for all leads, run the curl command above to inspect the actual JSON structure. The field name has been `telephone_number` since at least July 2026.