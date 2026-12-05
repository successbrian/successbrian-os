# Live Schema — Enrichment DB on K11-ALPHA (Sep 16 2026)

Normalized schema in `people` schema, NOT flat `people_unified.people`.

- people.people (211M+): id, first_name, last_name, city, state, primary_email, occupation, status, created_date, enriched_at, last_processed_by, tags
- people.emails (8M+): person_id, email, email_type, validation_status
- people.phones (1.2M+): person_id, phone, phone_type
- people.addresses (3.4M+): person_id, street, city, state, zip, address_type
- public.msv_queue (50K pending, gamma_fleet owned)

24h stats: ~5,185 new, ~5,176 no email, ~5,149 no occupation, ~5,185 no phone/address.
