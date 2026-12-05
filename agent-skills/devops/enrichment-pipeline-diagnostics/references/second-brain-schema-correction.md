# Second-Brain Schema Correction (Nov 15 2026)

## CRITICAL: Write table is `altair.second_brain`, NOT `public.second_brain`

The `second-brain` skill (user-owned, not curator-managed) still instructs `public.second_brain`. This is WRONG. Every future session following that skill will fail on INSERT.

**Live table:** `altair.second_brain` (id bigint, topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id, allm_pointer, etc.)

**What to do:** If you're writing to the second brain, use `INSERT INTO altair.second_brain`. If reading, query `altair.second_brain`.

## Also: knowledge_bridge table is `public.knowledge_bridge`

Columns: `source_agent`, `target_agent`, `message`, `urgency`, `created_at`, `read_at`, `read_count`, `last_read_by`
NOT: `target`, `category`, `content`.

## Enrichment queue is `successbrian_os.qwen_task_queue`

NOT `public.msv_queue` (table does not exist). Columns: `id`, `title`, `description`, `source`, `priority`, `status`, `created_at`, `started_at`, `finished_at`, `result`, `qwen_category`.
