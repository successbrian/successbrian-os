# altair.* Write-Back Schema (ecosystem_central DB)

The write-back tables live in the `altair` SCHEMA of the `ecosystem_central` database — NOT in
`public`. They differ from the `public.*` copies in the `altair` database. Always `\d` before
INSERT. Verified 2026-09-30 (both INSERTs failed once on guessed column names, then succeeded
after `\d`).

## altair.knowledge_bridge (in ecosystem_central)

Columns: `id`, `sender`, `target`, `subject`, `body`, `urgency`, `created_at`, `read_at`.

- Uses **`subject` + `body`**, NOT `message`. (`INSERT ... (message)` → `column "message" does not exist`.)
- `urgency` has a CHECK constraint: only `'routine' | 'important' | 'critical'` are allowed.
  `'high'` FAILS (`knowledge_bridge_urgency_check`). Use `'important'` or `'critical'`.
- `sender` defaults to `'meghan'`; set it explicitly to `'altair'`.
- `target` is NOT NULL.

Working insert:
```sql
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('altair', 'all', 'subject here', 'body here', 'important');
```

## altair.second_brain (in ecosystem_central)

Columns: `id`, `topic`, `category`, `content`, `confidence`, `source`, `verification`,
`confirmed_at`, `expires_at`, `session_id`, `tags`, `created_at`, `updated_at`.

- Uses **`topic` + `content`**, NOT `fact`/`facts`/`title`.
- `confidence` is TEXT, default `'high'`.
- `verification` is TEXT NOT NULL, default `'direct_query'`.
- **`expires_at` is NOT NULL with NO default** — you must supply it. Use
  `now() + interval '90 days'` (expiry > 90 days needs Brian's approval).
- `category` default `'general'`.

Working insert:
```sql
INSERT INTO altair.second_brain (topic, category, content, confidence, source, verification, expires_at, tags)
VALUES ('topic', 'infrastructure', 'content', 'high', 'altair-session-YYYY-MM-DD', 'verified',
        now() + interval '90 days', ARRAY['tag1','tag2']);
```

## Contrast with public.* (altair DB)

The `public.knowledge_bridge` table in the `altair` database is a DIFFERENT table and uses a
`message` column (see `ecosystem-health-check` SKILL.md "Column Name Pitfalls"). Do not assume
`message` works on `altair.knowledge_bridge` in `ecosystem_central`. Check which DB + schema you
are connected to before choosing column names.
