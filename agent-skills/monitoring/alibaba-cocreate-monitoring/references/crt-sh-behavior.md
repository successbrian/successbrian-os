# crt.sh Response Behavior Notes

## Observed Responses (Sep 16, 2026)

crt.sh queries in the Alibaba CoCreate monitor return three types of responses:

| Type | Content-Type | Result | Frequency |
|------|-------------|--------|-----------|
| JSON with entries | `application/json` | Domain data extracted, alert generated | Rare |
| JSON empty array | `application/json` | No results, no error | Occasional |
| HTML error page | `text/html; charset=UTF-8` | Skipped, logged as Non-JSON content-type | Common |

## Example Warning
```
[CT LOG] cocreate%2027%: Non-JSON content-type: text/html; charset=UTF-8
[CT LOG] alibaba%cocreate%: Non-JSON content-type: text/html; charset=UTF-8
```

## Root Cause
crt.sh rate-limits or blocks automated queries, returning its search page HTML instead of JSON. The URL-encoded patterns (%20 = space, %28/%29 = parentheses) appear in the log because the monitor logs the raw URL-encoded search pattern.

## Implications for Monitoring
- CT log checks are unreliable as a primary signal source
- Treat "0 domains from CT logs" as expected behavior, not failure
- If official Alibaba event domain registrations are critical, supplement with Google Dork queries (`site:createsites.com "cocreate"`) or WhoisXML API