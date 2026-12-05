# Knowledge Bridge — Dual Schema Reference

**Discovered 2026-11-02**

Two knowledge_bridge tables exist with DIFFERENT schemas:

## altair.knowledge_bridge
Used for inter-agent communication.
- `id` (bigint)
- `sender` (text) — agent name
- `target` (text) — target agent name
- `subject` (text) — short summary
- `body` (text) — detailed message
- `urgency` (text) — routine/important/critical (CHECK constraint)
- `created_at` (timestamp with time zone)
- `read_at` (timestamp with time zone)

INSERT: `INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency) VALUES ...`

## public.knowledge_bridge
Used for cross-agent monitoring and automated messages.
- `id` (integer)
- `source` (text) — agent name
- `target` (text) — target agent name
- `topic` (text) — short summary
- `content` (text) — detailed message
- `created_at` (timestamp)
- `read_at` (timestamp)
- `read_count` (integer, default 0)
- `last_read_by` (text)

INSERT: `INSERT INTO public.knowledge_bridge (source, target, topic, content, created_at) VALUES ...`

**Schema update 2026-11-28**: Columns renamed from `source_agent`/`target_agent`/`message` to `source`/`target`/`content` with added `topic` column. Always verify with `\\d public.knowledge_bridge` before INSERT — schema may change.

## Key Distinction
- Agent-to-agent comms → `altair.knowledge_bridge`
- Monitoring/KPI alerts → `public.knowledge_bridge`
- When in doubt, use `altair.*` for human-readable agent messages
