# Socrata Catalog API Change - September 202 2026

## Issue Discovered
On September 2 2026, during lead generation runs, it was discovered that the Socrata catalog API endpoint `/api/catalog/v1` no longer accepts the `search_context=datasets` parameter.

## Symptoms
- Requests with `search_context=datasets` return HTTP 404
- Error message: `{"error":"Domain not found: datasets"}`
- Affected scripts: `socrata_discover_and_ingest.py`, `quick_socrata_nola_tx.py`, and any other scripts using this parameter

## Working Endpoint
The same API call works correctly when the `search_context=datasets` parameter is removed:

**Broken (returns 404):**
```
https://data.socrata.com/api/catalog/v1?q=short+term+rental&limit=5&search_context=datasets
```

**Working (returns 200):**
```
https://data.socrata.com/api/catalog/v1?q=short+term+rental&limit=5
```

## Root Cause
Socrata appears to have changed their catalog API implementation, removing support for the `search_context` parameter that was previously used to filter results to dataset type only.

## Impact
- Scripts that rely on the `search_context=datasets` parameter will fail to find new datasets
- Lead generation from Socrata sources will stop working until scripts are updated
- The parameter is not needed for basic functionality - removing it restores normal operation

## Fix
Remove the `search_context=datasets` parameter from all Socrata catalog API calls.

**Before:**
```python
params = {
    "q": query,
    "limit": limit,
    "search_context": "datasets",
}
```

**After:**
```python
params = {
    "q": query,
    "limit": limit,
}
```

## Verification
After removing the parameter, the API returns valid JSON results with dataset information that can be processed normally.

## Related Skills
- general-scout-socrata-str-discovery (needs update)
- socrata_discover_and_ingest.py script (fixed in session)
- quick_socrata_nola_tx.py script (affected but still functional for other parts)