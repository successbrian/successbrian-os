# Sep 19, 2026 — Business Credit Scout Session

## Environment
- Reddit: ❌ 403 (IP-blocked)
- Twitter: ❌ 401 (no bearer token)
- HN Algolia comment-phrase: saturated (0 new across 8 query sets)
- HN about-field (Firebase): ❌ 0/40 yield (dead, was ~7% Sep 17)
- HN Show HN → GitHub matching: ❌ 0/20 matches (second consecutive cycle of 0 hits; was 0/32 Sep 18)

## Working Source
**SMB vertical repo cloning** — the ONLY source producing net-new leads this cycle.

### Repos cloned (Sep 19)
| Repo | Candidates | Status |
|------|-----------|--------|
| InvoiceShelf/invoiceshelf | 59 | ✅ |
| DoliCloud/dolibarr | 413 | ✅ (high dup rate within repo) |
| calcom/cal.com | 19 | ✅ |
| nocodb/nocodb | 80 | ✅ |
| open-mercato/open-mercato | (cached) | ✅ |
| frappe/erpnext | (cached) | ✅ |
| woocommerce/woocommerce | (cached) | ✅ |
| craterapp/crater | — | ❌ 404 |
| dolatcapital/point-of-sale | — | ❌ 404 |
| krayonlabs/pos-system | — | ❌ 404 |
| fiderio/fiderio | — | ❌ 404 |
| zohocorp/zoho-bookings | — | ❌ 404 |
| project-camp/project-camp | — | ❌ 404 |
| clutch/cycle | — | ❌ 404 |
| appsmith/appsmith | — | ❌ 404 |

### 9 of 15 SMB repos 404'd — verify existence before cloning

## Results
- 97 HN founders discovered via Algolia (Show HN + business terms)
- 40 HN about-field checks: 0 emails
- 20 HN→GitHub commits checks: 0 net-new (both hits already in DB)
- 571 raw SMB repo candidates → 64 unique emails → 32 checked against DB → 8 net-new (75% dedup rate)
- **8 prospects inserted**: IDs 290709016–290709023

## Key Lessons
- HN→GitHub username matching is confirmed broken for 2+ cycles — do NOT retry without SMB repo pivot
- HN about-field yield has collapsed to 0% — remove from active source list
- 9/15 SMB repos 404'd — verify repo existence before cloning, do not assume from skill docs
- 75% dedup rate against 9,795 existing credit-scout records — expect high overlap
