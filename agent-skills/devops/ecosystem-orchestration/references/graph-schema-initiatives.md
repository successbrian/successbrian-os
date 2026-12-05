# Graph Schema for Initiatives (MSV Enrichment Mapping)

As of 2026-09-13, the user requested mapping MSV scraping and enrichment processes into a new `graph` schema that starts with 'initiatives'. This is a placeholder for future work.

**Proposed Entities:**
- `initiative` (core node): id, name, description, status, start_date, end_date, owner_agent
- `msv_task` (related to initiative): task_id, person_id, status, claimed_at, completed_at, enrichment_data
- `enrichment_event` (outcome): event_id, person_id, msv_date, emails_added, phones_added, addresses_added, relatives_added
- `person` (from people_unified): id, first_name, last_name, msv_date, extra_data
- `address` (normalized): id, person_id, street, city, state, zip, source
- `email` / `phone`: similar to address

**Relationships:**
- initiative -> msv_task (one initiative can spawn many MSV tasks)
- msv_task -> person (task targets a person)
- person -> address/email/phone (enrichment writes)
- enrichment_event -> person (records successful write)
- person -> initiative (via task attribution)

**Next Steps:**
1. Create schema `graph` in database `altair` (or `ecosystem_central`).
2. Define tables as above with appropriate foreign keys.
3. Index on `person.id`, `msv_task.person_id`, `initiative.id`.
4. Consider materialized view for initiative progress: count of completed tasks, enrichment events per initiative.

**Related Skills:**
- `msv-enrichment-operations` (defines canonical metric: person writes via msv_date)
- `ecosystem-orchestration` (daily orchestration, health checks)
- `altair-workflow-discipline` (ask before changing schema)

**Verification:**
- Run `SELECT * FROM graph.initiative LIMIT 1;` after creation.
- Check that MSV workers log task initiative_id when claiming from queue.
- Ensure enrichment helper writes to graph.enrichment_event on successful msv_date update.