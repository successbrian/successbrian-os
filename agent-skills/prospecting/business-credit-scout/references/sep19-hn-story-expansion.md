# BC Scout Sep 19 2026 — HN Story Search Expansion Session

## Date
September 19, 2026 (cron session)

## Source Health Confirmed
| Source | Status | Evidence |
|--------|--------|----------|
| Reddit | ❌ DEAD | IP 403 all subreddits |
| Twitter/X | ❌ DEAD | 401 without bearer token |
| HN Algolia comment-phrase | ⚠️ SATURATED | 0/14+ new queries; 45%+ candidates already in DB |
| HN Algolia story search | ✅ WORKING | Recent Show HN stories (<72h) yield fresh founders |
| HN Algolia owner self-ID | ❌ 0/3 | "I own a business" / "I run a business" — 0 hits in story text |
| HN Firebase about-field | ❌ DEAD | 0/45+ yield (collapsed from ~7% Sep 17 to 0% Sep 18-19) |
| GitHub commits on HN founders | ✅ WORKING | 5 net-new from ~25 HN founders checked (~28% hit rate) |
| HN→GitHub username matching | ❌ BROKEN | 422 on underscore handles, 0/32+ username matches |
| web_search | ❌ DEAD | No person-level data for any niche |

## HN Algolia Story Search — Expansion Path

When HN founder search saturates (>90% DB overlap), search ultra-recent Show HN stories:

**Timestamp range (Sep 17-19, 2026):** `created_at_i>1758124800,created_at_i<1758384000`

**Working queries (Sep 19):** "show hn"(218), "show hn" entrepreneur(203), "show hn" bootstrap(429), "show hn" my startup(78), "show hn" founder(2209), "show hn" small business owner(37), "show hn" ecommerce(3), "show hn" business startup(240).

**Verified Sep 19 results:** 5 net-new leads from 25 HN founders via GitHub commits:
1. Damien Retzinger <damienwebdev@gmail.com> (id=290782027)
2. Ning Liang <ning.q.liang@gmail.com> (id=290782028)
3. Tommi Valtteri <tommi.valtteri@pm.me> (id=290782029) — name from email local-part
4. Cameron Robertson <cameron@airtime.network> (id=290782030) — name from handle
5. Cam Rail <camjrail@gmail.com> (id=290782031)

## HN Firebase About-Field — Definitively Dead

Checked 45+ HN users via Firebase API across Sep 17-19. 0 usable emails including high-karma users (scubakid k=1914, dhruvkar k=1850, dariusmonsef k=2254, solfox k=3769). Remove from active source list.

## HN Algolia REST API — Direct Access Required

Use `urllib.request` in Python scripts, NOT web_search. HN Algolia REST API at `https://hn.algolia.com/api/v1/search` returns real HN story data when called directly via urllib/curl-to-file.

## Name Parsing Notes (Sep 19)

- hulk-konen → email local-part tommi.valtteri → **Tommi Valtteri** (email local-part more reliable than git author name for handle authors)
- ccamrobertson → email cameron@airtime.network → **Cameron Robertson** (derive from handle)
- When git author name == HN handle, prefer email local-part for name derivation

## Pipeline Pattern (Sep 19 Cron Session)

1. HN Algolia story search (ultra-recent, <72h) → collect HN usernames
2. GitHub search/commits?q=author:{handle} (cloak-preview header, 10 req/min, 3s sleep) → extract name+email
3. Filter: skip noreply, github, +addressing, role-based, .lan, Chinese providers
4. Dedup against `people.emails` (email-based only)
5. Batch insert via psycopg2 DO block with RETURNING id
6. Verify via JOIN query

**Cron-safe Python:** write_file → terminal('python3 /tmp/script.py'). NEVER python3 -c or pipes.