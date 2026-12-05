# AnythingLLM Document Upload API Discovery — Aug 28, 2026

## Problem
The `/api/v1/workspace/{slug}/upload` endpoint returns **HTML (the web UI)** instead of JSON, causing `research-broadcaster.py` to throw exceptions on every push attempt.

## What We Know
- API key works: `GET /api/v1/workspaces` returns 15 workspaces correctly
- Auth header: `Authorization: Bearer <key>` works
- But: `POST /api/v1/workspace/{slug}/upload` with multipart/form-data returns 200 OK + HTML page

## Test Results
```bash
# This works - returns JSON
curl -H "Authorization: Bearer MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ" \
  http://localhost:3001/api/v1/workspaces

# This returns HTML (the AnythingLLM web UI)
curl -X POST \
  -H "Authorization: Bearer MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ" \
  -F "file=@test.txt" \
  -F "workspaceSlug=infrastructure-nodes" \
  http://localhost:3001/api/v1/workspace/infrastructure-nodes/upload
```

## Likely Causes
1. **Wrong endpoint** - The real document ingestion API might be different
2. **Missing header** - Might need `Accept: application/json` 
3. **Wrong form field names** - `workspaceSlug` vs `workspace_slug` vs something else
4. **API version mismatch** - The REST API might have changed
5. **Frontend route collision** - The `/upload` path might be a frontend route

## Next Steps to Resolve
1. Check AnythingLLM source code for actual document ingestion routes
2. Try `Accept: application/json` header
3. Try different form field names: `workspace`, `slug`, `collection`
4. Check if documents are added via a different endpoint entirely (e.g., `/api/v1/document/`)
5. Look at network tab in browser when uploading via UI

## Files to Check
- `/home/successbrian/anything-llm/server/routes/` (if exists)
- `/home/successbrian/anything-llm/server/models/documents.js`
- AnythingLLM GitHub repo for API documentation

## Workaround for Now
The research-broadcaster can still push to knowledge_bridge and intel_entities. Document ingestion to AnythingLLM is blocked until correct API is found.

## Verification
Once fixed, the response should be JSON like:
```json
{"success": true, "documents": [{"id": 123, "title": "test.txt", "status": "indexed"}]}
```
NOT an HTML page.