# Church Directory Extraction — Jul 7, 2026 Session

## Overview
Scanned 17 Atlanta metro church staff pages. 9 returned real email addresses. 110 raw emails found, 18 new people inserted into `people_unified`.

## Working Churches (with email yield)

| Church | URL | Emails | New Inserted |
|--------|-----|--------|-------------|
| North Atlanta Church of Christ (Sandy Springs) | nacofc.org/staff | 14 | 12 |
| Wieuca Road Baptist (Buckhead) | wieuca.org/staff/ | 19 | 2 |
| CPC Atlanta (Midtown) | cpcatlanta.org/about-us/staff/ | 13 | 3 |
| Trinity Presbyterian (Buckhead) | trinityatlanta.org/discover-trinity/staff | 18 | 0 |
| St. Thomas the Apostle (Smyrna) | sttacc.org/about/staff/ | 18 | 0 |
| St. James UMC (Buckhead) | stjamesatlanta.org/staff/ | 11 | 0 |
| Glenn Memorial UMC (Decatur) | glennumc.org/staff/ | 9 | 0 |
| Mount Vernon Presbyterian (Sandy Springs) | mvpchurch.org/staff/ | 6 | 0 |
| Dunwoody UMC | dunwoodyumc.org/staff/ | 2 | 0 |

## Failed Churches (no usable emails)
Peachtree Church (Buckhead), Johns Creek UMC (404), Gospel Hope Church (timeout), All Saints Episcopal, First Presbyterian Midtown (404), Oak Grove UMC (DNS), Peachtree Road UMC (404), Highland Hills Baptist (SSL error).

## Name Extraction Gap
Only churches using `firstname.lastname@domain` format (North Atlanta Church of Christ, some CPC Atlanta) yielded insertable full names. Churches with initial-only or single-word email prefixes (Trinity: `aclaytor@`, St. James: `aschmidt@`) could not be matched to full names from the HTML — the mailto-split technique extracts the email but the name heading is in a different DOM subtree on Squarespace/wix sites.

**Recommendation:** For initial-only emails, retry with the page's raw `__NEXT_DATA__` or JSON-LD context, or use `holehe` on the email to discover social profiles that reveal full name.

## School Directory Failure
14 Atlanta private/independent school staff pages checked. **Zero** returned usable emails — all 404, auth-blocked, or DNS failures. School directories are a dead end for Atlanta metro via curl.

## Dedup Experience
74% of extracted candidate leads (85/103) already existed in `people.people WHERE state='GA'`. The database is dense for church staff contacts from prior cycles. New insertions were mostly from churches not previously scraped (North Atlanta Church of Christ was new to the pool).

## Insertion Procedure Used
1. Fetch HTML via `urllib.request` with `Mozilla/5.0` UA
2. Regex-extract emails: `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`
3. Filter role-based (info@, contact@, office@, admin@, noreply@, webmaster@, service@, support@)
4. Filter image filenames (@1x, @2x, .png, .jpg)
5. mailto-split technique: split HTML on `<a[^>]*href="mailto:` anchors, extract staff name from nearest `<h[2-4]>` or `<strong>` preceding the mailto
6. Dedup via `SELECT first_name, last_name FROM people.people WHERE state='GA'`
7. Batch insert with `psycopg2.extras.execute_values` (page_size=500)
8. Insert into `people.emails` and `people.pipelines` (pipeline='oliabo_atlanta')

## City Assignment Pattern
- "Buckhead" in church name → "Atlanta"
- "Sandy Springs" → "Atlanta"
- "Smyrna" → "Smyrna"
- "Decatur" → "Decatur"
- "Midtown" → "Atlanta"
- Default → "Atlanta"
