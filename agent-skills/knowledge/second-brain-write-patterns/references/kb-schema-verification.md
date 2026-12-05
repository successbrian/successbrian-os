Schema verification notes from Sep 18 2026 AI Scout session.

knowledge_bridge ecosystem_central columns (verified via information_schema.columns):
- id (integer serial PK), source_agent (varchar), target (text), message (text), urgency (character varying), created_at (timestamp without time zone), read_at (timestamp), read_count (integer), last_read_by (text)

INSERT pattern: (source_agent, target, message, urgency, created_at)

Key lesson: skill documentation may not match live schema. Always query information_schema.columns before writing.

AI Scout results: 7 prospects inserted (IDs 290677846-290677852), HN Algolia 6 queries yielded 114 authors, all 4 requested platforms (Reddit/Twitter/YouTube/Quota) DEAD for AI email prospecting.