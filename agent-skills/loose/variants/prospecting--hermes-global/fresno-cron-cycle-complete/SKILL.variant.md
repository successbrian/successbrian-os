---
name: fresno-cron-cycle-complete
description: "Fresno scout cycle: orphans, web cURL, MLM discovery."
version: 1.0.0
author: Hermes Agent (autonomous)
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [prospecting, fresno, scout-cycle, cron, nashville]
    related_skills: [fresno-scout-cycle, fresno-web-curl-lead-discovery, postgres-oliabo-inserts]
---

# Fresno Cron Scout Cycle — Complete

Running as oliabo-fresno agent for Dream Big Fresno (Aug 15, 2026).
Territory: Fresno, Clovis, Madera, Visalia, Tulare, Hanford (75-mile radius).

## Key Fixes From Previous Cycles

Fix 1 — Temp table session scope: CREATE TEMP TABLE + COPY + INSERT must all run in a single psql process. Using separate pg() calls drops the temp table. Use CTE + VALUES instead:
```sql
WITH new_leads(first_name, last_name, ...) AS (
    VALUES ('First', 'Last'), ('First2', 'Last2')
)
INSERT INTO people.people (...) SELECT ... FROM new_leads n ...
```

Fix 2 — psql RETURNING output: psql -tA with RETURNING may output ID plus command tag (e.g. 269939995 newline INSERT 0 1). isdigit() fails on multi-line. Fix: parse with regex or avoid RETURNING — query by name+city after.

Fix 3 — Browser headers for 406: Use full Chrome headers:
```
-H 'User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
-H 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
-H 'Accept-Language: en-US,en;q=0.5'
```

Fix 4 — pg_exec undefined: Always define pg_exec() or use pg() for all calls.

Fix 5 — people_unified.people schema: NO full_name column (use first_name + last_name). NO notes column (use extra_data jsonb). pipelines.status CHECK only accepts prospect/suspect — NOT new. pipelines has FK to people(id) — delete pipeline rows before deleting people.

## Phase 1: Orphan Reconciliation
```python
CITY_ARRAY = ','.join(f"'{c}'" for c in CITIES)
sql = f"""
    INSERT INTO people.pipelines
        (person_id, pipeline, status, lead_score, city, state, country,
         entry_method, date_entered, created_at, updated_at)
    SELECT p.id, '{PIPELINE}', 'suspect', p.lead_score, LOWER(p.city), p.state, p.country,
           'orphan_reconciliation', NOW(), NOW(), NOW()
    FROM people.people p
    WHERE p.state = 'CA'
      AND LOWER(p.city) = ANY(ARRAY[{CITY_ARRAY}])
      AND p.id NOT IN (
          SELECT person_id FROM people.pipelines WHERE pipeline = '{PIPELINE}'
      )
    ON CONFLICT DO NOTHING;
"""
```
Result: 2,562 orphans linked.

## Phase 2: Web cURL Discovery
Working sources (with browser headers):
- bluemoonyogastudios.com — data-bg filenames + h3 headings
- fourcornersyoga.com — h3/h2 headings
- anewdawn.massagetherapy.com — meta tags
- rootedheart.yoga — Squarespace context JSON
- zendenstudio.wixsite.com — Wixsite headings
- fresnonutrition.com — headings

Garbage filter (reject if word in first/last name matches):
headshot, massage, health, body, life, fitness, coach, owner, contact, about,
news, search, subscribe, advertised, daily, privacy, virtual, risk, reiki,
stone, satisfaction, great, helpful, tips, separator, schedule, tuition,
location, journey, today, transformation, purpose, connection, growth,
practice, together, community, intro, why, how, what, your, you, this,
that, from, with, have, will, can, all, any, first, last, next, prev,
back, home, page, site, web, team, staff, members, people, directory,
listing, services, products, classes, courses, booking, appointment,
minutes, welcome, join, register, login, faq, blog, events, gallery,
portfolio, testimonial, review, rating, social, media, follow, share,
like, comment, unsubscribe, policy, terms, conditions, copyright,
reserved, rights, am, pm, days, months, year, date, price, cost, fee,
free, paid, premium, basic, standard, beginner, intermediate, advanced,
expert, professional, certified, licensed, registered, member, non,
resident, citizen, native, local, regional, national, international,
global, worldwide, world, earth, planet, nature, environment, social,
lemonmilk

## Phase 3: MLM Consultant Discovery
Use web_search with specific queries, then direct curl:
- "Fresno" "Arbonne" "independent consultant" -wikipedia -linkedin
- "Fresno" "herbalife" "wellness coach" site:*.com -wikipedia -linkedin
- "Clovis CA" "doTERRA" "wellness advocate" site:*.com -wikipedia

Leads found:
- Beth Gagliardi — Arbonne District Manager (wordpress blog)
- Susan E C Loucks — Arbonne consultant (beenverified)
- John Campise — Chiropractor (drjohnusa.com)

## Blocked Sources
- toweryogafresno.com — HTTP 406/captcha
- fresnoyogacompany.com — domain expired
- clovischamber.org — blocked (0 bytes)
- findyourtrainer.com — 404 / JS-rendered
- intently.co — JS-rendered names (emails only in static HTML)

## Results (Aug 26, 2026)
Phase 1 orphans linked: 2,562
Phase 2 web leads found: 39 (38 duplicates, 1 garbage cleaned)
Phase 3 MLM new leads: 3
Pipeline delta: 2,565 (841,899 to 844,464)