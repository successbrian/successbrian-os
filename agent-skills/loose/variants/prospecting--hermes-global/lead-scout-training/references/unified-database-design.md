# Unified Database Design v2 (June 12, 2026)

## The Problem
14 databases, 80+ tables, 4 places for emails, Redis + PG queues, overlapping status fields.

## The Solution: `people_unified`

14 tables, 1 database, 38 indexes, 8 constraints:

```
people_unified
└── people (schema)
    ├── people                 — 29 cols: identity + status + health + MLM + scoring
    ├── emails                 — one per email, holehe-tracked
    ├── phones                 — mobile, home, work  
    ├── addresses              — street, city, state, zip
    ├── urls                   — websites, blogs, articles
    ├── social_profiles        — instagram, twitter, youtube accounts
    ├── bios                   — biography, AI summary
    ├── mlm_affiliations       — companies, dates, ranks
    ├── pipelines              — status per opportunity (Oliabo, Le-Vel, etc.)
    ├── personal_connections   — relatives, survivors (obituaries/MSV)
    ├── social_connections     — followers, following (Instagram/Twitter)
    ├── conversations          — every interaction across all channels
    ├── tasks                  — work items (enrich, invite, follow up)
    └── email_tracking         — send, open, bounce, reply, click
```

## people Table Columns (29)
```
IDENTITY:     id | first_name | last_name | status | source | sources[]
LOCATION:     city | state | country | birthdate | deceased
HEALTH:       occupation | smoker | diabetic | weightloss | pain
CONTACT:      primary_email | whatsapp
MLM:          mlm_companies[] | interests[]
SCORING:      lead_score | tags[]
ENRICHMENT:   msv_date | msv_result | maigret_date | maigret_result
              searxng_date | searxng_result
FLEXIBLE:     extra_data JSONB | tags TEXT[]
ENGAGEMENT:   created_date | last_contact
```

## pipelines Table — Status per Opportunity
```
id | person_id (FK) | pipeline | status | city | state | country
email_id (FK) | phone_id (FK) | preferred_contact
date_entered | date_exited | entry_method | exited_reason | lead_score | notes
```

A person has ONE row in `people` and MANY rows in `pipelines`:
- Oliabo Edina: suspect → prospect → customer → downline
- Oliabo Chicago: never_approached → suspect → ...
- Le-Vel: closed_lost (not interested)
- Sipology: closed_lost (company collapsed)

## How It Works
1. Scraper finds a fragment → INSERT into `people`
2. MSV enriches → INSERT into `emails`, `phones`, `connections`
3. Create pipeline entry → `pipelines` with status
4. Create task → `tasks` with `task_type = 'send_invite'`
5. Sender picks up tasks → sends email → logs to `email_tracking`
6. Opens tracked → if opened, create `follow_up` task

## Key Differences from v1
| v1 (13 tables) | v2 (14 tables) |
|----------------|----------------|
| One status per person | pipelines table — status per opportunity |
| No health attributes | smoker, diabetic, weightloss, pain columns |
| No interests/interests | interests TEXT[] column |
| Single source | sources TEXT[] for provenance chain |

## Migrating Data
Schema file: `/home/successbrian/pipeline/people_unified_schema.sql`
