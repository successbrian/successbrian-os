# Health Scout Session — Sep 18, 2026 (HN→GitHub Focus)

## Context
Apple Podcasts saturated per Sep 16 milestone. Pivoted to HN Show HN → GitHub as primary channel. User requested Reddit/Twitter/health forums — all blocked in cron mode (Reddit login wall, Twitter rate-limited, forums DNS/bot detection).

## Channels Attempted

| Channel | Result | Notes |
|---------|--------|-------|
| Reddit (web_search) | ❌ 0 results | Login wall. `site:reddit.com` returns Wikipedia/institutional pages only |
| Twitter/X | ❌ Blocked | Rate-limited, no accessible endpoint in cron mode |
| Health forums | ❌ Blocked | Bot detection, DNS failures |
| Apple Podcasts API | ⚠️ Saturated | 19 podcasts returned, all existing DB contacts (0 new) |
| HN Algolia (Show HN) | ✅ 50 unique founders | 11 HN searches across health/diabetes/wellness/nutrition terms |
| HN→GitHub commits | ✅ 8 founders with emails | 11 queries returned data; 7 failed (422/no commits) |
| Podcast RSS (fresh feeds) | ⚠️ Generic emails only | Dr. Sasha High, Naina Varma, Rina Ahluwalia etc. all return hello@/admin@/info@ |

## HN→GitHub Leads Inserted (10 total)

| Name | Email | HN Project | Source |
|------|-------|-----------|--------|
| Andrew Childs | ac@glomerate.com | Type 1 Diabetes Simulator | HN: andrewchilds |
| Marton Piller | mrtn.pllr@gmail.com | DiabSistant - Diabetes Diary | HN: mrtnpllr |
| Benjamin Turtel | bturtel@gmail.com | Pensive - AI mental health coaching | HN: bturtel |
| Julian Flieller | julianflieller@yahoo.de | AthleteData - AI coach for endurance | HN: fliellerjulian |
| Kirill Shirinkin | kirill@hey.com | Sarvita - biological age tracking | HN: fodoj |
| Michal Pandy | mpmisko@gmail.com | Medical LLM API (Med-PaLM 2) | HN: mpmisko |
| Dane Pieri | dpieri@gmail.com | Premium Medical Marijuana | HN: dpieri |
| Omar Metwally | omar.metwally@gmail.com | Carly - voice health coach (Echo) | HN: osmode |
| Gianluca Bargelli | g.bargelli@gmail.com | NutriAssess - AI nutritionist | HN: proudlygeek |
| Sateesh Mandava | sateeshm@gmail.com | Personalized workouts/diet trainer | HN: smandava |

## HN→GitHub Degradation Data

| Date | Queries | Success | Failures | Success Rate |
|------|---------|---------|----------|-------------|
| Sep 16 | 7 | 5 | 2 | 71% |
| Sep 17 | 8 | 3 | 5 | 38% |
| Sep 18 | 18 | 8 | 10 (7×422 + 3×no commits) | 44% |

**Key finding:** Sep 18 introduced HTTP 422 errors for previously valid HN handles. This is a NEW failure mode distinct from 403 rate limits. GitHub API is rejecting some queries server-side.

## Failed HN Handles (Sep 18 — HTTP 422)
stretchbit, thriveapp, ImpactPharm, andrew_hogue, daniel_s, blaurenceclark

## Insert Pattern Used
Standard DO-block via psql subprocess (cron-safe):
1. Check email exists in `people.emails` → skip if found
2. Insert person into `people.people` (source='health-scout', tags=['health','glp1','blood-sugar','inflammation'], status='new')
3. SELECT id FROM people.people ORDER BY id DESC LIMIT 1
4. INSERT email INTO people.emails ON CONFLICT DO NOTHING

## Saturation Status
- Apple Podcasts: FULLY SATURATED (confirmed Sep 16, reconfirmed Sep 18 — 0 new contacts)
- HN→GitHub: DEGRADING (B channel, ~44% success rate, 422 errors increasing)
- GitHub API health-topic search: DEPRECATED (Pitfall #20)
- Reddit/Twitter/forums: BLOCKED in cron mode

## Recommendations
1. HN→GitHub: Space queries 8-10s apart, treat 422 as rate-limited (wait 60s, retry once, skip after 2 consecutive)
2. After 3× 422 or 5 total failures in a session → pivot to knowledge bridge or Brian-sourced manual research
3. Consider exploring Podchaser as next frontier (mentioned in existing skill docs but not yet tested)
4. Reddit/Twitter/forums require foreground browser session or ask Brian for manual research
