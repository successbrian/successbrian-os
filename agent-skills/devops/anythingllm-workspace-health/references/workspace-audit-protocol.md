# Workspace Audit Protocol

Run this when asked "is AnythingLLM up to date?" or when fresh data needs verification.

## 1. Service health
```bash
sudo systemctl is-active anythingllm-server.service
curl -s -o /dev/null -w "%{http_code}" http://localhost:3001
```
Expected: `active` + `200`.

## 2. Full workspace inventory
```bash
sudo -u postgres psql -d anythingllm -c "SELECT w.id, w.name, w.slug, COUNT(wd.\"docId\") AS doc_count, MIN(wd.\"createdAt\") AS oldest, MAX(wd.\"createdAt\") AS newest FROM workspaces w LEFT JOIN workspace_documents wd ON w.id = wd.\"workspaceId\" GROUP BY w.id, w.name, w.slug ORDER BY w.id;"
```
Compare `newest` to today. If it's 30+ days ago, the workspace is stale.

## 3. Orphan check
```bash
echo "DB-registered: $(sudo -u postgres psql -d anythingllm -t -A -c 'SELECT COUNT(*) FROM workspace_documents;')"
echo "Files on disk: $(ls /home/successbrian/anything-llm/storage/documents/custom-documents/*.json 2>/dev/null | wc -l)"
```

## 4. ID verification
When someone references a workspace by number, cross-check against the inventory. The ID sequence has gaps (1-6 exist, then jumps to 45-54). There is NO workspace 7, 8, 9, ..., 44.
