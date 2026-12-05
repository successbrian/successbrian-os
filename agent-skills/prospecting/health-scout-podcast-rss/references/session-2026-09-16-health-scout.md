# Health Scout Session Reference — 2026‑09‑16

## Goal
Find 5–10 health prospects discussing blood sugar, inflammation, GLP‑1, Ozempic; insert names + emails into `people.people` and `people.emails`.

## Source status (verified in cron mode)
| Source | Result | Detail |
|--------|--------|--------|
| Apple Podcasts RSS | ✅ Working | iTunes Search API + RSS email extraction produced leads |
| GitHub commits | ✅ Working | `health-scout-github` path available |
| YouTube comments | ✅ Working | `health-scout-youtube` path available |
| Reddit | ❌ Blocked | Login wall; `old.reddit.com` returns non‑JSON redirects |
| Twitter/X | ❌ Blocked | Rate‑limited |
| Health forums | ❌ Blocked | Cloudflare bot detection |
| Web search | ⚠️ Poor | Returns only WebMD/Mayo/Wikipedia |

## Working Apple Podcasts queries (tested 2026‑09‑16)
- `Ozempic weight loss doctor podcast`
- `semaglutide type 2 diabetes podcast`
- `GLP-1 inflammation connection podcast`
- `blood sugar management podcast`

## Verified lead examples (people_unified DB)
| ID | Name | Email | Status |
|----|------|-------|--------|
| 290551379 | Ana McKenna | ana@ana-mckenna.com | new |
| 290551374 | Dr LifeWellMD | drkumar@lifewellmd.com | new |
| 290551373 | Elizabeth McGann | e@elizabethmcgann.com | new |
| 290551363 | TaShawn Davis | tashawndavisrn@gmail.com | new |
| 290549609 | Louise Adams | louise@untrapped.com.au | new |
| 288816308 | April King | aprilkingbodyhacks@gmail.com | new |
| 288812771 | Esther Yunkin | yunkin@mac.com | new |
| 288812769 | Elizabeth McGann | e@elizabethmcgann.com | new |
| 288812689 | Taylor McD | taylormaemcdd@gmail.com | new |
| 288766509 | Campbell Clinic | kyle@podcircle.com | new |

## Junk patterns rejected (keep this list in the validator)
- Names: `Podcast`, `Show`, `Network`, `Media`, `Health`, `Club`, `Inc`, `LLC`, `Production`, `BBC Service`, `WMNF Tampa`, `HOT JOHNS`, `Candace Design`, `Ping Productions`, `Dr Haver`, `Coryn Mom`, `Audaciousaging Nyc`
- Emails: `noreply@`, `no-reply@`, `sentry@`, `wixpress@`, `example@`, `wordpress@`, `mailgun@`, `git@`, `bot@`, `user@`, `image@`, `file@`, `asset@`, `logo@`, `admin@`, `support@`, `contact@`, `info@`, `press@`, `careers@`, `sales@`, `marketing@`, `editor@`, `podcast@`, `feedback@`, `hello@`, `booking@`, `webmaster@`, `media@`, `customercare@`, `questions@`, `office@`, `assistance@`, `customerservice@`, `show@`, `reply@`
- Hosting domains: `acast.com`, `anchor.fm`, `megaphone.fm`, `schedulr.co`, `blubrry.com`, `libsyn.com`

## DB verification pattern
```sql
SELECT p.id, p.first_name, p.last_name, p.primary_email, p.status
FROM people.people p
LEFT JOIN people.emails e ON e.person_id = p.id
WHERE p.source = 'health-scout' AND p.status = 'new'
ORDER BY p.id DESC;
```
Target: ≥ 5 new records with non‑empty name + email pairs.

## Session lesson
The multi‑batch approach (Apple Podcasts → GitHub → YouTube) is the reliable path. Do **not** spend time on Reddit/Twitter/forums in cron mode; they are blocked. Quality gates (name validation, email block lists, deduplication) are essential — several junk leads were inserted early in the session and had to be cleaned up.
