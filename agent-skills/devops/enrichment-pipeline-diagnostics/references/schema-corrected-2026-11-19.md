# Schema Corrections — Enrichment Pipeline (Updated Nov 19 2026)

## V4 Pro Balance Table (CRITICAL — location changed)
**Table: `successbrian_os.v4pro_balance_history`**
- **Database: `ecosystem_central`** (NOT successbrian_os — the schema is in that DB)
- **Columns:** `available` (bool), `usd` (numeric), `checked_at` (timestamp)
- **NOT in:** altair, postgres, people_unified, successbrian_os databases
- **Query:** `psql -h localhost -U successbrian -d ecosystem_central -t -A -c "SELECT available, usd, checked_at FROM successbrian_os.v4pro_balance_history ORDER BY checked_at DESC LIMIT 1;"`

## OIABO_LEADS Table (people_unified.public)
**Table: `public.oliabo_leads` in people_unified DB**
- id, city, full_name, email, phone, location_city, location_state, source, source_url, notes, search_keywords, status, quality_score, metadata, discovered_at (timestamp), last_processed_by, msv_data (jsonb), enriched_at, msv_phones, msv_relatives, msv_addresses, msv_error
- **Status values:** new, holehe_verified, holehe_no_match, npi_verified, npi_no_match
- **NO closing stage** — leads sit in verification statuses indefinitely
- Enrichment: 51% have email, 24% have phone, 6% have both
- Quality scores: 50-85 range

## PEOPLE_PEOPLE Table (people_unified.public)
**Table: `public.people_people`**
- id, first_name, last_name, full_name, city, state, created_at
- NO enrichment_state field, NO primary_email, NO whatsapp, NO source column
- Total ~36 records, 28/36 missing phone numbers
- NO `people.people` table exists in any schema

## KNOWLEDGE_BRIDGE Tables (Multi-Database)
**altair DB → public.knowledge_bridge:**
- id, target, source, message, created_at, resolved_at, resolved_by
- **NO sender column, NO subject column**

**postgres DB → altair.knowledge_bridge:**
- Different column set — ALWAYS `\\d` before writing

**people_unified DB → public.knowledge_bridge:**
- Different column set — ALWAYS `\\d` before writing

**CRITICAL:** Never assume knowledge_bridge columns are the same across databases. Always verify with `\d` on the specific table.

## SECOND_BRAIN Tables (Multi-Database)
**altair DB → public.second_brain** AND **altair.second_brain:**
- id, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id, created_at, access_count, last_accessed_at, last_reviewed_at
- **altair DB has the richest entries**

**people_unified DB → public.second_brain:**
- id, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id
- Fewer columns, fewer entries

**altair DB → altair.second_brain:**
- Same columns as public.second_brain but fewer entries

**successbrian_os DB → NO second_brain table exists**

## RECHECK_REGISTRY (Multi-Database)
**altair DB → altair.recheck_registry:**
- id, subject, content, category, source, cadence_days, cadence_label, last_verified_at, status, verified_by, note, created_at

**successbrian_os DB → public.recheck_registry:**
- Different column set

## ENRICHMENT_THROUGHPUT_HISTORY (people_unified)
**Table:** `public.enrichment_throughput_history` in people_unified
- Columns: id, run_timestamp, records_enriched, emails_added, phones_added, addresses_canonicalized, occupations_filled, quality_pass_rate, missing_email, missing_phone, missing_address, missing_occupation, queue_depth, blockers, created_at
- Column is `run_timestamp`, NOT `checked_at`
- **successbrian cannot query this table** — permission denied

## ECOSYSTEM.AGENTS (altair DB)
**Table:** `ecosystem.agents` in altair DB
- Agents: altair (vp), dealsdesk (vp), gina (director), learning (specialist), learning-bot (worker), lyra (director), meghan-alpha (ceo), oliabo-lead (vp), reconciliation (specialist), reconciliation-bot (worker), seo-scout (vp), vera (vp)

## ECOSYSTEM.TASKS (altair DB)
**Table:** `ecosystem.tasks` in altair DB
- id, project_id, name, description, task_type, status, priority, assignee_agent, assigned_by_agent, estimated_hours, actual_hours, due_date, started_at, completed_at, depends_on_task_id, estimated_cost_usd, actual_cost_usd, vendor, tags, notes, created_at, updated_at

## ECOSYSTEM.REVENUE (altair DB)
**Table:** `ecosystem.revenue` in altair DB
- Columns: id, project_id, asset_id, source, amount_usd, revenue_date, revenue_type, recurrence, status, invoice_ref, notes, created_at
- **Empty** — zero entries in last 7+ days

## OLIAbo_EVENTS (people_unified)
**Table:** `public.oliabo_events` in people_unified
- Columns: id, name, event_date, metro, registrations, status, created_at
- NO event_type column — use `name` instead

## OLIAbo_FINANCES (people_unified)
**Table:** `public.oliabo_finances` in people_unified
- NO financials table — finances are in `public.oliabo_finances`

## Huddle Tables (postgres DB)
- huddle_messages, huddle_tasks, huddle_reviews, huddle_notifications, huddle_agreements, huddle_sessions, huddle_agenda_items, huddle_vps, huddle_schedule
- NO huddle_followups table exists

## Key Player Tables (postgres DB → successbrian)
- public.key_players, public.key_player_touches, public.key_player_identifiers

## Agent Dreams Tables
- altair DB → altair.agent_dreams (exists)
- postgres DB → public.agent_dreams (exists)
- people_unified DB → NO agent_dreams table
