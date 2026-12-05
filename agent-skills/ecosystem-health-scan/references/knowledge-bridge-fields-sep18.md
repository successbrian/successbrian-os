# Knowledge Bridge & Action Items — Verified Schemas (Sep 18 2026)

Session lesson: Guessing column names wastes 3+ round-trips per table.

## public.knowledge_bridge
- COLUMNS: id, target, source, message, created_at, resolved_at, resolved_by
- DO NOT USE: type, content (wrong column name - it's message)
- Typical query: SELECT source, target, message, created_at FROM public.knowledge_bridge WHERE created_at > NOW() - INTERVAL '6h' ORDER BY created_at DESC;

## public.agent_dreams
- COLUMNS: id, agent, category, title, content, key_findings (jsonb), created_at
- DO NOT USE: status, priority (wrong column names)
- Typical query: SELECT agent, category, title, created_at FROM public.agent_dreams ORDER BY created_at DESC LIMIT 10;

## public.action_items
- COLUMNS: id, description, domain, priority, status, assigned_to, created_at
- DO NOT USE: title (wrong - column is description), description with title inside
- Priority values: now, next_session, this_week, someday (CHECK CONSTRAINT)
- Status values: pending, in_progress, done, failed (CHECK CONSTRAINT)

## public.second_brain
- COLUMNS: id, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id, created_at, access_count, last_accessed_at, last_reviewed_at
- DO NOT USE: title (wrong - column is topic), note (wrong - column is content), status (no such column)

## altair.content_queue
- COLUMNS: id, page_name, keyword, hook, capture_destination, headline, paragraph_1-3, email_form_config, systeme_link, status, marked_for_review, rotation_schedule, created_at, notes
- Schema: Lives in altair schema, NOT public - query as altair.content_queue or connect to altair DB

## General Pre-Flight (ALWAYS do this first)
1. Verify table exists: SELECT table_schema, table_name FROM information_schema.tables WHERE table_name = 'tablename';
2. Verify columns: SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = 'X' AND table_name = 'Y' ORDER BY ordinal_position;
3. THEN build your query
