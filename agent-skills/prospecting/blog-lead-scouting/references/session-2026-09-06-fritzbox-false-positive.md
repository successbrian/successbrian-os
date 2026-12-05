# Blog Scout False Positive Incident: Residential Local Domains (Sep 6, 2026)

## Incident
During a blog-scout intent-targeted run on 2026-09-06, one inserted prospect was identified as a false positive:
- **Name**: Kerem Özdemir
- **Email**: keremozdemir@mac.fritz.box
- **Source**: SokolskyNikita/personal-site-sokolsky-me (GitHub repo)

The `.fritz.box` TLD is used for home-router mDNS (Multicast DNS) addresses, making this email non-contactable and unsuitable for outreach.

## Root Cause
The `is_valid_candidate()` function in `blog_scout_intent_run.py` only rejected `.local` and `.invalid` TLDs:
```python
if email_l.endswith('.local') or email_l.endswith('.invalid'):
    return False
```
It did not block other residential/local domains like `.fritz.box`, `.localhost`, `.lan`, etc.

## Fix
Updated `is_valid_candidate()` to reject a comprehensive list of non-contactable TLDs:
```python
# Reject .local / .invalid / residential-local domains (router mDNS, etc.)
_LOCAL_TLDS = ('.local', '.invalid', '.fritz.box', '.localhost', '.lan',
               '.internal', '.test', '.myfip.net')
if any(email_l.endswith(tld) for tld in _LOCAL_TLDS):
    return False
```

## Verification
- Removed the false positive record from the database (1 person row + 1 email row)
- All other 11 prospects from the run retained (verified personal emails: gmail, .ie, educational, etc.)
- No regression: normal personal emails still pass validation
- Added unit-test style verification in ad-hoc script (cleaned after use)

## Prevention
- This residential-domain check is now part of the standard blog-scout validation pipeline
- Future runs will automatically filter out router mDNS, localhost, and other non-contactable domains
- Skill documentation updated in Mastodon Email Extraction Quality Filtering section (Sep 5, 2026)

## Impact
- Prevents wasted outreach efforts on non-deliverable addresses
- Improves overall data quality of blog-scout prospect stream
- Maintains focus on contactable, real-person bloggers seeking help with blogging