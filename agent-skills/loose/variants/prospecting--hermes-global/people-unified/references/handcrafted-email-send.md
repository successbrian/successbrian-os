# Hand-Crafted Email Send — 250/day Edina

Each email is individually researched, scored, and written from scratch. No templates.

## Pre-Send Validation Pipeline (3am → send time)

Runs in order. Each tool enriches the person's record in the DB. Results are queried at send time.

| Step | Tool | What It Finds | Writes To |
|------|------|---------------|-----------|
| 1 | **Holehe** | Email validity (found on FB, Insta, Twitter, etc.) | `emails.holehe_status` |
| 2 | **Maigret** | Social profiles across 400+ sites | `social_profiles` |
| 3 | **MSV** | People search: addresses, phones, relatives | `emails`, `phones`, `addresses`, `connections` |
| 4 | **SearXNG** | Web presence: news, articles, mentions | `urls`, `bios` |

The overnight enrichment script (`overnight-enrichment.py`) runs at 3am and processes the top 300-350 prospects through all 4 tools.

## Dynamic Scoring During Research

At send time, each person gets researched individually. Their DB score is adjusted based on what we find:

```
Base score: from DB (or 40 if null)
Add:
  +20  — MLM background (Sipology, Amway, Herbalife, etc.)
  +15  — Health/wellness professional (nurse, chiropractor, fitness coach, nutritionist)
  +5   — Social profile found (per platform: Instagram, Twitter, LinkedIn, etc.)
  +5   — Interests listed in DB
  +5   — Educator (teacher, principal)
  +2-3 — Web mentions (news articles, blog posts)
Cap:   — 99
Min:   — 0
```

## 90+ Hitter Scoring Rules

90-99 is reserved for true hitters:
- CEO, founder, president, billionaire
- Built 100K+ person downlines
- 30+ years in MLM
- People who would be ON STAGE, not in the audience

To break 90, they need at least 2 elite signals:
1. C-suite / founder title in occupation
2. MLM depth (score_bonus >= 20)
3. Wealth indicators (billionaire, millionaire, founder, CEO)

Without at least 2, cap at 89 regardless of other bonuses.

## Send Time Research Flow (per person)

```
1. Query DB for: occupation, interests, tags, mlm_companies, 
                  msv_result, maigret_result, searxng_result, 
                  social_profiles, bios, urls, personal_connections

2. Run SearXNG live search: "{first} {last} {city} Minnesota"

3. Calculate adjusted score from findings

4. Write email opening from research:
   - Occupation → "I see you work as a {occupation}."
   - MLM → "You have experience with {company}."
   - Social → "I noticed your Instagram: @{handle}."
   - Web → "I was reading about you and saw {snippet}..."
   - Nothing found → "I was looking at people in {city} and your name came up."

5. Send signed as "Best, Meghan, Brian Lathe's AI Assistant"

6. Log to email_tracking + conversations

7. Wait 45-60 seconds, repeat
```

## Schedule

| Day | Enrichment Start | Send Start | Count | Gap |
|-----|-----------------|------------|-------|-----|
| Mon-Fri | 3:00 AM | 6:00 AM | 250 | 60s |
| Sat-Sun | 3:00 AM | 9:00 AM | 350 | 45s |

## Key Scripts

- `overnight-enrichment.py` — 3am, full pipeline (holehe + maigret + SearXNG)
- `edina-june25-send.py` — send script (research + write + send)
