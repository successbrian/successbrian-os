# General Scout Guard Gaps — Confirmed Sep 18-19, 2026

These guard gaps were found via post-run verification of live DB inserts. All are confirmed with real data, not theoretical.

## Gap 1: BAND/RECORDS Keywords Missing from BUSINESS_NAME_RE
- **Found**: "Chasing Records" <chasingrecordsband@gmail.com> passed both script and trigger guards
- **Root cause**: BUSINESS_NAME_RE has `RECORDINGS` but not `RECORDS`. The word boundary `\bRECORDINGS?\b` matches "RECORDINGS" and "RECORDING" but not "RECORDS".
- **Fix**: Add `RECORDS?` to BUSINESS_NAME_RE in both script and trigger
- **Affected**: Both `general-scout-methodology` and `general-scout-podcast-rss` scripts

## Gap 2: Substack Relay Domains Pass Validation
- **Found**: `idea33@substack.com`, `veganmarathoner@substack.com` passed all email validation
- **Root cause**: Substack.com is not in BAD_EMAIL_HOST_DOMAINS. Substack hosts podcasts and newsletters — emails are platform-relay, not personal.
- **Fix**: Add `substack.com` to BAD_EMAIL_HOST_DOMAINS or post-run filter

## Gap 3: Foreign Domains (.ca, .au, .de) Pass Unchecked
- **Found**: `alex@insiderwine.ca`, `jeling@extremenetworks.com.au`, `mail@alexander-meisolle.de` all passed validation
- **Root cause**: Script only blocks specific TLDs not country-code domains. Foreign domains are 4x more likely to be business/relay.
- **Fix**: Consider rejecting .ca/.au/.de/.fr unless domain matches person-name pattern

## Gap 4: SHOW/PODCAST Keywords Missing from Trigger (Sep 19 confirmed)
- **Fix**: Add `\b(SHOW|PODCAST|EPISODE|RADIO|NETWORK|MOMPRENEUR)\b` to trigger regex

## Gap 5: No Email Domain Check in Trigger (Sep 19 confirmed)
- **Fix**: Add domain allowlist check to trigger or filter before INSERT

## Recommended Trigger Regex Additions
```sql
AND full_name !~ '\b(RECORDS|BAND|GROUP|COLLECTIVE|DUO|TRIO|QUARTET|ENSEMBLE)\b'
AND email !~ '@(substack\.com|blogspot\.com|wordpress\.com|wixpress\.net|squarespace\.com)'
```