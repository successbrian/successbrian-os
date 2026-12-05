# Heartbeat Schema Checklist — Oct 28 CDT

## Tables and their correct column names

### ecosystem_central.public.knowledge_bridge
Columns: `id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by`
**NOT** `source_agent, target, content, priority` (that schema is from a different database or the deprecated altair schema).

### ecosystem_central.successbrian_os.enrichment_throughput_history
Columns: `id, checked_at, records_enriched, emails_added, phones_added, addresses_canonicalized, quality_pass_rate, missing_email, missing_phone, missing_address, missing_occupation, queue_depth, blockers, source`
**NOT** `created_at` — the timestamp column is `checked_at`.
ALL field columns have NOT NULL with default 0 — passing NULL causes INSERT failure.

### ecosystem_central.public.people_people
Columns: `person_id (UUID), organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation`
**NO address column** — address is a separate enrichment vector on `people_unified.people`.

## INSERT gotchas
- **psql -c** fails on semicolons, parentheses, and quotes in text values. Always use heredoc (`<<'EOF'`) or Python subprocess for complex INSERTs.
- **knowledge_bridge**: `urgency` is varchar(20), NOT priority. Use 'high'/'normal'/'low'.
- **enrichment_throughput_history**: all int columns default to 0 — pass 0, not NULL.

## psql -c shell escaping
Complex text values (blockers, notes, descriptions) containing semicolons, parentheses, or quotes will corrupt `psql -c`. Use heredoc:
```
psql -h localhost -U successbrian -d ecosystem_central <<'EOF'
INSERT INTO ... VALUES ('text with (parens) and quotes; and semicolons');
EOF
```
Or use Python subprocess with parameterized queries.
