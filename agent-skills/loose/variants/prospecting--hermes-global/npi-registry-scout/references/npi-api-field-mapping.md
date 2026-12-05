# NPI API Field Mapping

## Verified Field Names (Aug 8, 2026)

### basic object
- `first_name` — often ALL CAPS
- `last_name` — often ALL CAPS

### addresses array
Each address has:
- `address_purpose` — `'LOCATION'` or `'MAILING'`
- `address_type` — `'DOM'` or `'INT'`
- `city` — city name
- `state` — 2-letter state code
- `telephone_number` — **NOT** `telephone`
- `fax_number`
- `postal_code`
- `country_code`
- `country_name`

### CRITICAL FIELD NAME DIFFERENCES

| What you want | WRONG field name | CORRECT field name |
|---------------|------------------|-------------------|
| Practice city | — | `addresses[].city` where `address_purpose == 'LOCATION'` |
| Practice phone | `telephone` | `telephone_number` in LOCATION address |
| Address purpose filter | `address_type` | `address_purpose` |

## Example Provider Record

```json
{
  "basic": {
    "first_name": "EDWARD",
    "last_name": "SOON",
    ...
  },
  "addresses": [
    {
      "address_1": "2217 W SIERRA AVE",
      "address_purpose": "MAILING",
      "address_type": "DOM",
      "city": "FRESNO",
      "state": "CA",
      "telephone_number": "559-225-2952",
      "postal_code": "937111235"
    },
    {
      "address_1": "1300 E SHAW AVE STE 155",
      "address_purpose": "LOCATION",
      "address_type": "DOM",
      "city": "FRESNO",
      "state": "CA",
      "telephone_number": "559-431-6886",
      "postal_code": "9371079"
    }
  ]
}
```

## Extraction Pattern

```python
for addr in provider.get("addresses", []):
    if addr.get("address_purpose") == "LOCATION":
        loc_city = addr.get("city", "").title()
        phone = addr.get("telephone_number", "")
        break
```
