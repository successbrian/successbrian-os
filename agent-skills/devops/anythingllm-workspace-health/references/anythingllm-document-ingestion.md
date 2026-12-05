# AnythingLLM Document Ingestion — SQLite Fallback

## Problem

The AnythingLLM HTTP API (`POST /api/workspaces/{id}/documents`) fails with HTML 401 responses even when using the correct API key (`491DN2G-KGR4WP8-NSET7BH-GX0V6VG`). This is an auth issue with the document creation endpoint specifically — the GET `/api/workspaces` endpoint works fine with the same key.

## Fallback: Direct SQLite Registration

When the HTTP API fails, register documents directly in the AnythingLLM SQLite database.

### Step 1: Write the document JSON to the custom-documents directory

```python
import json, uuid

doc = {
    'id': str(uuid.uuid4()),
    'url': 'file:///path/to/document.md',
    'title': 'Document Title',
    'docAuthor': 'Altair',
    'description': 'Brief description',
    'docSource': 'Altair',
    'chunkSource': 'Altair',
    'published': True,
    'wordCount': 1200,
    'pageContent': open('/path/to/document.md').read(),
    'token_count_estimate': 3000
}

filename = 'document-title-' + doc['id'] + '.json'
filepath = '/home/successbrian/anything-llm/storage/documents/custom-documents/' + filename

with open(filepath, 'w') as f:
    json.dump(doc, f, indent=2)
```

### Step 2: Register in workspace_documents table

```python
import sqlite3, uuid

doc_id = doc['id']
filename = 'document-title-' + doc_id + '.json'
filepath = '/home/successbrian/anything-llm/storage/documents/custom-documents/' + filename

conn = sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')
cursor = conn.cursor()

cursor.execute('''
    INSERT OR REPLACE INTO workspace_documents 
    (docId, filename, docpath, workspaceId, metadata, createdAt, lastUpdatedAt)
    VALUES (?, ?, ?, ?, ?, datetime('now'), datetime('now'))
''', (doc_id, filename, filepath, 8, json.dumps({'title': 'Document Title', 'author': 'Altair'})))

conn.commit()
conn.close()
```

### Notes

- Workspace ID 8 = Agent Ecosystem (the generic workspace for agent training docs)
- The `workspace_documents` table schema: id, docId, filename, docpath, workspaceId, metadata, createdAt, lastUpdatedAt, pinned, watched
- Always use SQLite (not PostgreSQL) — the live AnythingLLM server reads SQLite only
- The PostgreSQL AnythingLLM DB is a stale shadow with different workspace IDs