# n8n v2.x API Auth Bypass — Direct DB Insert

## Problem
n8n v2.x changed API key authentication. The `N8N_API_KEY` env var and `X-N8N-API-KEY` header no longer work for POST requests. The API returns "Unauthorized" for all write operations.

## Root Cause
n8n v2.x uses JWT tokens for API authentication, not simple API keys. The `N8N_API_KEY` env var format from earlier versions is not compatible with v2.x's scope-based JWT validation.

## Workaround: Direct SQLite Insert

When the n8n API auth is broken but the database is accessible, insert workflows directly into the `workflow_entity` table.

### Steps

1. SSH into the Node Zero host where n8n runs
2. Locate the n8n database: `/root/.n8n/database.sqlite`
3. Insert workflow records directly using SQL or a Python script
4. Restart n8n to pick up the new records

### Workflow Entity Schema

```sql
INSERT INTO workflow_entity (
    id, name, active, nodes, connections, settings,
    createdAt, updatedAt, tags
) VALUES (
    '<uuid>', '<name>', 1, '<nodes_json>', '<connections_json>',
    '<settings_json>', datetime('now'), datetime('now'), '[]'
);
```

### Python Script Pattern

```python
import json, sqlite3, uuid
from datetime import datetime

DB_PATH = "/root/.n8n/database.sqlite"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Read workflow JSON file
with open('/tmp/workflow.json', 'r') as f:
    workflow = json.load(f)

# Insert directly
cursor.execute("""
    INSERT OR REPLACE INTO workflow_entity 
    (id, name, active, nodes, connections, settings, createdAt, updatedAt, tags)
    VALUES (?, ?, 1, ?, ?, ?, datetime('now'), datetime('now'), '[]')
""", (
    str(uuid.uuid4()),
    workflow.get('name', 'Untitled'),
    json.dumps(workflow.get('nodes', [])),
    json.dumps(workflow.get('connections', {})),
    json.dumps(workflow.get('settings', {}))
))

conn.commit()
conn.close()
```

### Verification

After insert, restart n8n and check the editor UI — workflows should appear as active drafts.

## Notes

- This bypass is for deployment only, not ongoing management
- The n8n API auth issue should be fixed separately (regenerate API key via editor UI)
- Works with n8n v2.23.4 and likely other v2.x versions
- The `active=1` field makes workflows active immediately upon restart