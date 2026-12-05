# Critical DB Column Names — Don't Get Wrong Twice

Schema mismatches that cost a full session's work (Sep 17, 2026). Verify before inserting.

## public.agent_dreams
**WRONG:** `dream`, `title` as only field
**RIGHT:** `content` (not `dream`), `title` (optional), `category` (required, default='training'), `agent` (default='real-estate-lead')

```sql
INSERT INTO public.agent_dreams (agent, category, title, content, created_at)
VALUES ('altair', 'escalation', 'My Title', 'My content here', NOW());
```

## public.second_brain
**WRONG:** `title`, `verified`
**RIGHT:** `topic` (not `title`), `verification` (not `verified`), `content` (not `message`), `tags` is `text[]` (use ARRAY[] syntax, not JSON string)

```sql
INSERT INTO public.second_brain (topic, category, content, confidence, source, verification, tags, expires_at)
VALUES ('my-topic', 'incident', 'content here', '0.9', 'altair-observation', 'inference', ARRAY['a2a','huddle'], NOW() + INTERVAL '7 days');
```

## public.knowledge_bridge
**Simple:** `target`, `source`, `message`, `created_at` — all straightforward.
**Note:** `urgency` CHECK constraint requires 'routine', 'important', or 'critical' (not 'normal').
