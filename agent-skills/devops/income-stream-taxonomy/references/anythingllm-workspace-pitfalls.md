# AnythingLLM Workspace Creation Pitfalls (Aug 23)

## Problem

AnythingLLM API `/api/workspace/{slug}/documents` returns HTML (SPA), not JSON. The REST API requires proper auth headers and may need service restart after workspace creation.

## Working Pattern

```bash
# Create workspace via API
curl -s -X POST -H "Authorization: Bearer anythingllm" -H "Content-Type: application/json" \
  -d '{"name":"Name","slug":"slug","vectorTag":"slug-'$(date +%s)'","openAiTemp":0.7,"openAiHistory":20,"chatProvider":"ollama","chatModel":"nvidia/nemotron-3-ultra-550b-a55b:free","topN":5,"chatMode":"chat","similarityThreshold":0.25}' \
  http://localhost:3001/api/workspaces

# Verify in SQLite (source of truth)
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT id, name, slug FROM workspaces;"
```

## Pitfall

API may return 200 with HTML (SPA shell) even on success. Always verify in SQLite. Restart AnythingLLM service if new workspaces don't appear.

```bash
systemctl restart anythingllm-server
```

## Verification Checklist

- [ ] API call returns 200
- [ ] SQLite shows new workspace with correct slug
- [ ] Workspace appears in AnythingLLM UI after service restart
- [ ] `anythingllm_workspace_ids` in money_flow matches actual slug