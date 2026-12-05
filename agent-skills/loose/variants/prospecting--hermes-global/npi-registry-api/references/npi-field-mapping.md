# NPI Registry API Field Mapping

Verified against `npiregistry.cms.hhs.gov/api/` on 2026-08-13.

## Top-Level Response

```json
{
  "results": [...],
  "enumeration_count": 1234,
  "version": "2.1"
}
```

⚠️ **Pitfall (Aug 17, 2026):** The `enumeration_count` field can return 0 even when `results` contains valid providers. Always check `len(results)` instead of relying on `enumeration_count`.

## Provider Object (`results[*]`)

| Field | Path | Type | Notes |
|-------|------|------|-------|
| NPI | `number` | string | Unique identifier |
| First name | `basic.first_name` | string | |
| Last name | `basic.last_name` | string | |
| Credential | `basic.credential` | string | e.g. "MD", "DC" |
| Taxonomy | `taxonomies[*].desc` | string | Primary specialty |
| Enumeration type | `enumeration_type` | string | "NPI-1" = individual, "NPI-2" = organization |

## Addresses Array (`addresses`)

Each address has `address_purpose`:

| Purpose | Meaning |
|---------|---------|
| `LOCATION` | Practice location — use this for phone and city |
| `MAILING` | Mailing address — usually not useful for local targeting |

⚠️ Pitfall: The field is `address_purpose`, NOT `address_type`.

## Phone Number

```python
phone = addr.get('telephone_number', '')
```

⚠️ Pitfall: The field is `telephone_number`, NOT `telephone`.

## City

```python
city = addr.get('city', '')
```

Extracted from the `LOCATION` address. This is the provider's office city, which may differ from the city queried.

## Example Response Fragment

```json
{
  "basic": {
    "first_name": "STEPHEN",
    "last_name": "ALBRACHT",
    "credential": "DC"
  },
  "number": "1104066563",
  "enumeration_type": "NPI-1",
  "taxonomies": [
    {"desc": "Chiropractor"}
  ],
  "addresses": [
    {
      "address_purpose": "LOCATION",
      "city": "FRESNO",
      "state": "CA",
      "postal_code": "93720-1234",
      "telephone_number": "559-225-4945"
    }
  ]
}
```

## Query Construction

Always include `enumeration_type=NPI-1` to filter out organizations.

## Rate Limit

~1,000 queries/day per IP is safe. Use 0.3s delay between requests.
