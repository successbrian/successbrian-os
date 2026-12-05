# NPI API Field Name Fix (Jul 20, 2026)

## Problem
The NPI Registry API returns phone numbers in the `addresses` array under key `telephone_number`, NOT `telephone`.

## Incorrect Code
```python
return addr.get('telephone', '')  # Returns empty string
```

## Correct Code
```python
return addr.get('telephone_number', '')  # Works - extracts actual phone
```

## Raw NPI API Response Structure
```json
{
  "addresses": [
    {
      "address_type": "LOCATION",
      "city": "FRESNO",
      "state": "CA",
      "telephone_number": "559-320-2667",  // <-- Correct field name
      "postal_code": "937106825"
    }
  ]
}
```

## Impact
- Before fix: All NPI leads had phone column empty
- After fix: Phone numbers properly extracted from API response

## Verification
Run: `curl -sL "https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&taxonomy_description=physician&limit=1"` and check that `telephone_number` appears in the output.