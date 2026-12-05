# AnythingLLM Direct Ingestion — SQLite Fallback
## When the HTTP API returns HTML 401 instead of JSON

### Step 1: Write JSON document
Path: `/home/successbrian/anything-llm/storage/documents/custom-documents/<docId>.json`

```json
{
  "id": "<md5hash_first_12_chars>",
  "title": "Document Title",
  "doc_content": "# Markdown content here...",
  "createdAt": <unix_timestamp_ms>,
  "updatedAt": <unix_timestamp_ms>
}
```

### Step 2: Register in SQLite
Database: `/home/successbrian/anything-llm/server/storage/anythingllm.db`

```sql
INSERT INTO workspace_documents (docId, filename, docpath, workspaceId, metadata, createdAt, lastUpdatedAt)
VALUES ('<docId>', '<filename>.json', 'custom-documents/<docId>.json', <workspace_id>,
  '{"title": "Document Title", "tags": ["tag1", "tag2"]}',
  datetime('now'), datetime('now'));
```

### Schema (workspace_documents)
Columns: id, docId, filename, docpath, workspaceId, metadata (JSON), createdAt, lastUpdatedAt, pinned, watched.
**NO `title` column** — title goes in metadata JSON as `{"title": "..."}`.

### Workspace IDs (SQLite, live)
- 7: DealsDesk
- 8: Agent Ecosystem
- 9: Hardware Fleet
- 11: Oliabo Campaign
- 12: Infrastructure & Nodes

### Orphan Crisis
3,618 JSON files on disk at custom-documents/. Only 190 linked in workspace_documents. 
94.7% orphan rate. Always do BOTH steps — write file AND register in DB.
Writing a file without registering creates an invisible orphan.
