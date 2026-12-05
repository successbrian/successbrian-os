# CDC Pipeline: PostgreSQL → AnythingLLM (Aug 23 2026)

**Problem:** Ground truth lives in PostgreSQL (ecosystem_central.inv_builds, altair.agent_dreams, leads_db, llm_trainer, raw_dump_enrichment_queue). AnythingLLM is a lagging read-only cache. Manual ingestion failing.

**Solution:** Change-data-capture pipeline: PostgreSQL WAL → transformation → AnythingLLM SQLite `workspace_documents` upsert. No HTTP API (auth broken) — direct SQLite writes only.

## Architecture

```
PostgreSQL (Primary)          Transform Layer           AnythingLLM (SQLite)
┌─────────────────┐           ┌─────────────────┐      ┌──────────────────┐
│ inv_builds      │─── WAL ──▶│ pgoutput plugin │───▶  │ workspace_docs   │
│ agent_dreams    │   stream  │ + logical       │      │ (Ecosystem_State)│
│ leads_db        │           │ replication     │      │                  │
│ llm_trainer     │           │ slot            │      │                  │
│ raw_dump_queue  │           │                 │      │                  │
└─────────────────┘           └─────────────────┘      └──────────────────┘
```

## Implementation Options

### Option A: pgoutput + Python consumer (Recommended)
```python
# cdc_consumer.py — runs as systemd service on K11-Alpha
import psycopg2, sqlite3, json
from psycopg2.extras import LogicalReplicationConnection

# 1. Create replication slot (one-time)
# SELECT pg_create_logical_replication_slot('anythingllm_cdc', 'pgoutput');

# 2. Start replication
conn = psycopg2.connect(
    "dbname=ecosystem_central user=successbrian",
    connection_factory=LogicalReplicationConnection
)
cur = conn.cursor()
cur.start_replication(
    slot_name='anythingllm_cdc',
    decode=True,
    options={'publication_names': 'anythingllm_pub'}
)

# 3. Consume changes
def consume(msg):
    # msg.data contains JSON: {action: 'I/U/D', table: 'inv_builds', data: {...}}
    change = json.loads(msg.data)
    transform_and_upsert(change)
    cur.send_feedback(flush_lsn=msg.data_start)

cur.consume_stream(consume)
```

### Publication Setup (one-time on PostgreSQL)
```sql
-- Create publication for tables we want to sync
CREATE PUBLICATION anythingllm_pub FOR TABLE
  inv_builds,
  agent_dreams,
  content_ideas,
  content_intelligence,
  raw_dump_enrichment_queue;

-- Grant replication to successbrian
ALTER USER successbrian REPLICATION;
```

### Transform Logic
```python
def transform_and_upsert(change):
    table = change['table']
    action = change['action']  # I=insert, U=update, D=delete
    data = change['data']
    
    # Map PostgreSQL table → AnythingLLM workspace + document
    mapping = {
        'inv_builds': ('Ecosystem_State', lambda d: f"node-{d['build_name']}"),
        'agent_dreams': ('Ecosystem_State', lambda d: f"dream-{d['agent_name']}-{d['dream_at']}"),
        'content_ideas': ('Dynamic_Lead_Enrichment', lambda d: f"idea-{d['id']}"),
        'content_intelligence': ('Core_SOP_Library', lambda d: f"intel-{d['id']}"),
        'raw_dump_enrichment_queue': ('Dynamic_Lead_Enrichment', lambda d: f"enrich-{d['id']}"),
    }
    
    if table not in mapping:
        return
    
    workspace_name, doc_id_fn = mapping[table]
    doc_id = doc_id_fn(data)
    
    # Upsert directly to AnythingLLM SQLite
    db = sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
    
    if action == 'D':
        db.execute("DELETE FROM workspace_documents WHERE docId = ?", (doc_id,))
    else:
        # Get workspace ID by name
        ws_row = db.execute("SELECT id FROM workspaces WHERE name = ?", (workspace_name,)).fetchone()
        if not ws_row:
            return
        ws_id = ws_row[0]
        
        db.execute("""
            INSERT INTO workspace_documents (docId, filename, docpath, workspaceId, metadata, createdAt, lastUpdatedAt)
            VALUES (?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            ON CONFLICT(docId) DO UPDATE SET
                metadata = excluded.metadata,
                lastUpdatedAt = excluded.lastUpdatedAt
        """, (doc_id, f"{doc_id}.json", f"custom-documents/{doc_id}.json", ws_id, json.dumps({
            "title": doc_id,
            "tags": [table, action.lower()],
            "source_table": table,
            "source_data": data
        })))
    db.commit()
```

## Handling Schema Drift
- Add `ALTER TABLE` detection via PostgreSQL event triggers
- Version-transformed documents with `schema_version` in metadata
- Backfill script for historical data: `pg_dump --data-only --table=inv_builds | transform`

## Delete Propagation
- PostgreSQL DELETE → CDC stream → SQLite DELETE by docId
- Soft-delete option: add `deleted_at` to metadata instead of hard delete

## Batch vs Streaming
| Mode | Latency | Complexity | Use Case |
|------|---------|------------|----------|
| Streaming (pgoutput) | <5 min | Medium | Production sync |
| Batch (hourly pg_dump) | ~1 hour | Low | Backup/initial sync |

## Idempotency
- `docId` derived from primary key (stable across updates)
- `ON CONFLICT(docId) DO UPDATE` handles re-delivery
- `lastUpdatedAt` always refreshed

## Monitoring
```bash
# Check replication lag
psql -c "SELECT slot_name, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS lag FROM pg_replication_slots WHERE slot_name = 'anythingllm_cdc';"

# Check AnythingLLM doc counts
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db "SELECT w.name, COUNT(wd.id) FROM workspaces w LEFT JOIN workspace_documents wd ON w.id = wd.workspaceId GROUP BY w.name;"
```

## Deployment
- systemd service: `anythingllm-cdc.service` on K11-Alpha
- Auto-restart on failure
- Logs to `/home/successbrian/logs/anythingllm-cdc.log`
- Alert if replication lag > 10 min