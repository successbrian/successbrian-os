# Nov 8 2026 — Schema Discovery (Cron Heartbeat)

## KEY FINDING (VERIFIED Nov 8 ~13:46 CDT): ecosystem_central.public.people_people HAS enrichment fields inline

**Correct schema (verified live):**
- person_id: UUID (PK, gen_random_uuid())
- organization_id: UUID
- first_name: varchar(100)
- last_name: varchar(100)
- handle_or_nickname: varchar(100) (NOT NULL)
- email: varchar(255)
- phone: varchar(50)
- is_primary_contact: boolean (default true)
- notes: text
- created_at: timestamp with time zone (NOT NULL)
- occupation: text

**36 records total. 0 missing email, 0 missing occupation, 28 missing phone = 8/36 fully enriched (22.22%).**

Enrichment lives inline — NOT in separate junction tables for this table.

Note: people_unified.public.people_people is a DIFFERENT table (47 rows, integer PK, NO enrichment columns). Separate tables: people_emails (53 rows), people_occupations (64 rows). DO NOT confuse the two.

## Two knowledge_bridge schemas — different databases, same name

- **ecosystem_central.public.knowledge_bridge**: source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by
- **people_unified.public.knowledge_bridge**: agent_name, intel_type, severity, title, summary, full_report, source_urls, raw_data, processed_at

INSERT into ecosystem_central uses the source_agent/target_agent schema. INSERT into people_unified uses agent_name/intel_type.

## V4Pro status: -$0.01 (unavailable)

Balance check returns `f|-0.01` (false, negative). No cloud enrichment available. Ollama only has qwen2.5:7b and qwen2.5:3b running.

## msv_queue not accessible

Owned by gamma_fleet — permission denied for successbrian user. No enrichment via msv.

## No new people in 24h

0 records created in people_unified in last 24h.