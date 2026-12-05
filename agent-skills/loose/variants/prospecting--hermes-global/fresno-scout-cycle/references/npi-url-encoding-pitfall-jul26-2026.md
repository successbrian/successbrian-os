# NPI API URL Encoding Pitfall (Jul 26, 2026)

## Problem
Multi-word taxonomy descriptions (e.g., "massage therapist", "acupuncturist") cause URL control character errors when using `urllib.request.urlopen()`:

```
URL can't contain control characters. '/api/?versi
```

## Root Cause
Python's `urllib.request` is strict about URL encoding. Spaces and special characters in query parameters must be properly encoded.

## Working Fix
Use curl instead of urllib.request (as in `scripts/npi-fresno-discovery.py`):

```python
def curl_json(url):
    """Fetch JSON from NPI API with proper headers"""
    cmd = ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36', url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    ...
```

OR manually encode with `urllib.parse.quote()`:

```python
taxonomy_encoded = urllib.parse.quote(taxonomy.replace(' ', '+'))
params = f"version=2.1&state=CA&city={city}&taxonomy_description={taxonomy_encoded}&limit=200&enumeration_type=NPI-1"
```

## Recommended Taxonomies for Fresno
These single-word taxonomies work without encoding issues:
- nutritionist
- dietitian  
- wellness
- fitness

Multi-word taxonomies that need special handling:
- "massage therapist" → "massage+therapist"
- "acupuncturist" → "acupuncturist" (works fine, just tested)