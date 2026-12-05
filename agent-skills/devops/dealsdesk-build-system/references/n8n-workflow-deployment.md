# n8n Workflow Deployment — Direct DB Insertion & SSH Path

## Problem
n8n v2.x REST API returns "Unauthorized" even with a valid `N8N_API_KEY`. The API key in the database (`user_api_keys` table) doesn't match what n8n expects from the `N8N_API_KEY` env var, or n8n v2.x changed the auth mechanism. The `N8N_API_KEY` env var in systemd does NOT work for REST API calls in n8n v2.x.

## Primary Path: SSH + n8n CLI Import
Deploy workflows via SSH to Node Zero using the n8n CLI:

### SSH Key Setup
Add the SSH public key to Node Zero's aiprofits user:
```bash
# On Node Zero (as root)
echo '<public_key>' >> /home/aiprofits/.ssh/authorized_keys
chmod 600 /home/aiprofits/.ssh/authorized_keys
```

### Deploy via SSH
```bash
# Copy workflow JSONs to Node Zero
scp workflow.json aiprofits@100.118.196.66:/tmp/

# Import via n8n CLI (use full path)
ssh aiprofits@100.118.196.66 "
  N8N_CLI='/root/.npm/_npx/a8a7eec953f1f314/node_modules/n8n/bin/n8n'
  $N8N_CLI import:workflow --input /tmp/workflow.json --activeState fromJson
"
```

### Activate Workflows in DB
```bash
ssh root@100.118.196.66 "
  sqlite3 /root/.n8n/database.sqlite \"
    UPDATE workflow_entity SET active = 1 WHERE name LIKE '%Gemini%' OR name LIKE '%Penny%';
  \"
  systemctl restart n8n
"
```

## Fallback: Direct SQLite Insertion
When the n8n CLI is unavailable, insert workflows directly into the n8n SQLite database.

### Database Location
- `/root/.n8n/database.sqlite` (when n8n runs as root)
- Or `/home/<user>/.n8n/database.sqlite`

### Workflow Table Schema
```sql
INSERT OR REPLACE INTO workflow_entity 
(id, name, active, nodes, connections, settings, staticData, pinData, versionId, triggerCount, meta, parentFolderId, createdAt, updatedAt, isArchived, versionCounter, description, activeVersionId, nodeGroups)
VALUES (?, ?, 0, ?, ?, ?, NULL, NULL, ?, 0, ?, NULL, ?, ?, 0, 1, NULL, NULL, '[]')
```

### Python Script Pattern
```python
import json, sqlite3, uuid
from datetime import datetime

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]

for path in workflow_files:
    with open(path) as f:
        wf = json.load(f)
    wf_id = str(uuid.uuid4())
    nodes = json.dumps(wf.get('nodes', []))
    connections = json.dumps(wf.get('connections', {}))
    settings = json.dumps(wf.get('settings', {}))
    sql = '''INSERT OR REPLACE INTO workflow_entity 
    (id, name, active, nodes, connections, settings, staticData, pinData, versionId, triggerCount, meta, parentFolderId, createdAt, updatedAt, isArchived, versionCounter, description, activeVersionId, nodeGroups)
    VALUES (?, ?, 0, ?, ?, ?, NULL, NULL, ?, 0, ?, NULL, ?, ?, 0, 1, NULL, NULL, '[]')'''
    cursor.execute(sql, (wf_id, wf.get('name', path), nodes, connections, settings, wf_id, '{}', now, now))

conn.commit()
conn.close()
```

### Notes
- `active=0` means draft (not activated)
- `versionCounter=1` starts at 1
- `nodeGroups='[]'` is required (not NULL)
- After insertion, n8n needs to be restarted to pick up new workflows
- The n8n editor UI will show workflows as "draft" until manually activated
- The n8n CLI `import:workflow` command uses colon syntax that may need the full path to the n8n binary
- The n8n API key in the database is a JWT token format in n8n v2.x — the old `N8N_API_KEY` env var format does NOT work for REST API calls
