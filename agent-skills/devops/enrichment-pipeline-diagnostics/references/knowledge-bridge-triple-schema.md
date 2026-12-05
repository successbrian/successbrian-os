# Knowledge Bridge — Triple Schema Reality (Oct 17 CDT)

Three distinct knowledge_bridge tables exist across the ecosystem. They are NOT interchangeable.

## ecosystem_central.public.knowledge_bridge
Columns: `source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by`
Urgency values: 'routine', 'important', 'critical' (CHECK constraint)
Used by: general agent messaging

## people_unified.public.knowledge_bridge
Columns: `id, agent_name, intel_type, severity, title, summary, full_report, source_urls, raw_data, processed_at`
Used by: Oliabo Lead, enrichment pipeline agents

## ecosystem_central.altair.knowledge_bridge
Columns: `id, sender, target, subject, body, urgency, created_at, read_at`
Urgency values: 'routine', 'important', 'critical' (CHECK constraint)
Schema: `altair` (NOT `public`)
Used by: Altair agent messaging, A2A hub replacement when Mavity hub is disabled

## Key Rule
**Always `\d <schema>.<table>` on the exact target before INSERT.** Column names, table location, and even database ownership differ across all three. The `altair.knowledge_bridge` uses `sender/target/subject/body/urgency` — NOT `source_agent/target_agent/message/urgency`.

## INSERT Examples
```sql
-- ecosystem_central.public (message-based)
INSERT INTO public.knowledge_bridge (source_agent, target_agent, message, urgency)
VALUES ('altair', 'meghan', 'Status update here', 'routine');

-- people_unified.public (intel-based)
INSERT INTO public.knowledge_bridge (agent_name, intel_type, severity, title, summary)
VALUES ('enrichment-worker', 'pipeline', 'info', 'Job complete', 'Done');

-- ecosystem_central.altair (sender-based)
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('altair-enrichment', 'altair', 'Heartbeat', 'All clear', 'routine');
```
