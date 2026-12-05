# `people_unified` Database (v2 — June 12, 2026)

## What It Is
A clean-slate PostgreSQL database with 14 normalized tables replacing the legacy 80+ table mess across 14 databases. Single source of truth for all agent leads.

## Connection Details
```
Host: 127.0.0.1 (or 100.118.53.47 via Tailscale)
Port: 5432
DB:   people_unified
Schema: people
User: memory_writer (or successbrian for schema ops)
Pass: Mem0ry_Wr1t3!2026
```

Schema file: `/home/successbrian/pipeline/people_unified_schema.sql`

## Tables (14 total, 38 indexes, 8 constraints)

### people (29 columns)
id | first_name | last_name | status | source | sources[]
city | state | country | birthdate | deceased
occupation | smoker | diabetic | weightloss | pain
primary_email | whatsapp | lead_score | mlm_companies[] | interests[]
msv_date | msv_result | maigret_date | maigret_result
searxng_date | searxng_result
tags[] | extra_data JSONB
created_date | last_contact

**status:** suspect → prospect → customer → downline → upline → crossline → vendor → other

### emails
id | person_id (FK) | email | email_type | holehe_status | source | created_at

### phones
id | person_id (FK) | phone | phone_type | last_tried | created_at

### addresses
id | person_id (FK) | street | city | state | zip | country | address_type | created_at

### urls
id | person_id (FK) | url | url_type | title | source | last_checked | is_active | created_at

### social_profiles
id | person_id (FK) | platform | profile_url | handle | username | followers | following | bio | last_scraped | created_at

### bios
id | person_id (FK) | bio_text | source | summary | confidence | created_at | updated_at

### mlm_affiliations
id | person_id (FK) | company | role | date_joined | date_left | is_current | rank | source | confidence | notes | created_at | updated_at

### pipelines (status per opportunity)
id | person_id (FK) | pipeline | status | city | state | country
email_id (FK) | phone_id (FK) | preferred_contact
date_entered | date_exited | entry_method | exited_reason | lead_score | notes | created_at | updated_at

Pipeline statuses: suspect, prospect, customer, downline, upline, crossline, closed_won, closed_lost, dormant, never_approached

### personal_connections (obituaries, MSV)
id | person_id (FK) | connected_name | connected_person_id (FK) | source | notes | created_at

### social_connections (Instagram, Twitter)
id | person_id (FK) | platform | connection_name | connection_handle | connection_url | relation_type | source | created_at

### conversations
id | person_id (FK) | channel | direction | subject | body | summary
sentiment | conversation_date | duration_minutes
follow_up_needed | follow_up_date | metadata JSONB | created_at

### tasks
id | person_id (FK) | task_type | event_date | due_date | status | priority
assigned_to | notes | created_at | completed_at

Task types: send_invite, follow_up, social_scrape, manual_call, research, msv_enrich

### email_tracking
id | email_id (FK) | person_id (FK) | event_type | event_date | source
ip_address | user_agent | metadata JSONB | created_at

Event types: sent, opened, bounced, replied, unsubscribed, clicked

## Key Differences from Legacy

| Legacy (80+ tables, 14 DBs) | Unified (14 tables, 1 DB) |
|---------------------------|---------------------------|
| 4 places for emails | One emails table |
| Redis + PG queues | Status columns route work |
| msv_status + enrichment_status + status | One msv_result per tool |
| No task tracking | tasks table |
| Can't tell what MSV found | msv_result = found | not_found |
| Leads in 5+ tables | One people table |
| Frazer/NPI names no enrichment path | tasks with msv_enrich |

## Send Exclusion Rules
```sql
-- Never send to:
--   pipelines.status IN ('customer','downline','upline')
--   pipelines.status IN ('closed_lost','dormant')
--   people.deceased = true
```
