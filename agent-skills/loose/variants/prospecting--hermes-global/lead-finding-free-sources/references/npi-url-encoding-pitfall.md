# NPI API URL Encoding Pitfall

**Discovered:** Jul 7, 2026 (Chicago suburb crawl — 9 suburbs, 5,692 leads)

## The Bug

Multi-word city names and taxonomy descriptions contain spaces that break literal string-concatenated URLs:

```python
# BROKEN — spaces in URL cause "URL can't contain control characters"
params = f"version=2.1&state=IL&city={city}&taxonomy_description={tax}&limit=200"
url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
```

This fails with: `urllib.error.URLError: <urlopen error URL can't contain control characters...>`

## The Fix

Always use `urllib.parse.urlencode`:

```python
import urllib.parse

params = urllib.parse.urlencode([
    ("version", "2.1"), ("state", state), ("city", city),
    ("taxonomy_description", tax), ("limit", "200")
])
url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
```

## Affected Values

**Multi-word suburbs that FAIL without encoding:**
`arlington heights`, `oak park`, `des plaines`, `mount prospect`, `hoffman estates`, `downers grove`, `orland park`, `tinley park`, `oak lawn`, `park ridge`, `harwood heights`

**Multi-word taxonomy descriptions that FAIL without encoding:**
`nurse practitioner`, `massage therapist`, `physical therapist`, `social worker`, `occupational therapist`, `registered nurse`, `licensed practical nurse`

**Single-word suburbs that happen to work without encoding** (but still encode to be safe):
`naperville`, `evanston`, `schaumburg`, `skokie`, `berwyn`, `cicero`, `glenview`, `norridge`, `niles`

## Rule

**Always use `urllib.parse.urlencode` for ALL NPI API calls.** It handles spaces, special characters, and non-ASCII city names correctly. Never use f-string or + concatenation for NPI query parameters.
