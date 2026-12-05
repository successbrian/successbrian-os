# Knowledge Bridge Cross-DB Schema Difference — Discovered 2026-11-01

The `knowledge_bridge` table has DIFFERENT column names in each database. This is NOT a documentation error — these are genuinely different schemas for different purposes.

## altair.public.knowledge_bridge (agent messaging)
| Column | Type | Purpose |
|--------|------|---------|
| id | integer | PK |
| source_agent | varchar(100) | Agent who sent |
| target_agent | varchar(100) | Agent who receives |
| message | text | Message body |
| urgency | varchar(20) | normal/critical |
| created_at | timestamp | Message time |
| read_at | timestamp with tz | Read timestamp |
| read_count | integer | Number of reads |
| last_read_by | text | Who last read it |

Query: `SELECT source_agent, target_agent, message, created_at FROM knowledge_bridge ...`
Filter: `read_count = 0` for unread.

## ecosystem_central.public.knowledge_bridge (broadcast messages)
| Column | Type | Purpose |
|--------|------|---------|
| id | integer | PK |
| source | text | Sender (agent name or 'all') |
| target | text | Recipient ('all', 'altair', agent name) |
| message | text | Broadcast message |
| created_at | timestamp | Broadcast time |
| resolved_at | timestamp with tz | When resolved |
| resolved_by | text | Who resolved it |

Query: `SELECT source, target, message, created_at FROM knowledge_bridge ...`
Filter: `resolved_at IS NULL` for unresolved.

## CRITICAL: Always query the right DB
- Agent huddles and messages → `altair.public.knowledge_bridge`
- Broadcasts, daily assessments, system alerts → `ecosystem_central.public.knowledge_bridge`
- If you query the wrong DB, you'll get wrong column errors AND miss data
