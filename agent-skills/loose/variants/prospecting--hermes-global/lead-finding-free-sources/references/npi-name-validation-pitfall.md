# NPI Name Validation — ALL-CAPS Pitfall (Jul 6, 2026)

## The Bug

A strict regex `re.match(r"^[A-Z][a-z]+$", first_name)` silently rejects every NPI provider whose name appears in all-caps in the database. The NPI Registry API returns names in whatever case the provider submitted — many are ALL CAPS.

## Impact

In the Nashville metro crawl (Jul 6, 2026):
- **With strict regex:** 42 providers found
- **With lenient `is_real_name()`:** 9,649 providers found
- **230x increase** — all from removing the silent rejection of all-caps names

## Names That Were Missed

Real examples from the NPI database that the strict regex dropped:
- "BOLA" (NPI provider "Bola Ajibola", nutritionist)
- "CHUKWUEMEKA", "OSARO", "NWADIKE" — common West African names in all caps
- "GWENDOLYN" — all-caps names from provider self-reporting

## The Fix

```python
def is_real_name(name):
    """Lenient check — accepts ALL-CAPS, mixed case, hyphenated. Rejects only junk."""
    if not name or len(name) < 2:
        return False
    if re.match(r'^[0-9]+$', name):       # pure numbers → skip
        return False
    if not name[0].isalpha():              # must start with letter
        return False
    bad = {'info', 'contact', 'admin', 'office', 'npi', 'test', 'demo',
           'none', 'null', 'unavailable', 'not applicable', 'the', 'and'}
    if name.lower().strip() in bad:
        return False
    return True
```

## Why This Happens

The NPI Registry API (`npiregistry.cms.hhs.gov/api/`) returns provider self-reported data. The `basic.first_name` field is a free-text string that providers enter during registration — there's no case normalization. Some systems output all-caps, some use title case, some use lowercase. Never assume case convention.

## Prevention

Always use `is_real_name()` or equivalent lenient validation for NPI name filtering. The only things to reject are:
- Pure numeric strings
- Single characters
- Known non-person tokens (info, contact, admin, etc.)
- Empty/null values
