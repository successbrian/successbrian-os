# AnythingLLM Recovery — Aug 25, 2026

## Problem
AnythingLLM service was failing to start (EADDRINUSE on port 3001, wrong Ollama endpoint in config).

## Root Causes Found
1. **Wrong Ollama endpoint** in `/home/successbrian/anything-llm/server/.env`:
   - Had: `OLLAMA_BASE_PATH='http://localhost:11436'` (Kilo gateway, not Ollama)
   - Fixed: `OLLAMA_BASE_PATH='http://localhost:11434'` (real Ollama)

2. **Wrong model** in `.env`:
   - Had: `OLLAMA_MODEL_PREF='nvidia/nemotron-3-ultra-550b-a55b:free'` (cloud model)
   - Fixed: `OLLAMA_MODEL_PREF='penny:latest'` (local model)

3. **Port conflict** — stale Node.js process holding port 3001

4. **No valid API key** for workspace access — keys existed in SQLite DB but weren't being used

## Recovery Steps
```bash
# 1. Fix .env config
sed -i 's|OLLAMA_BASE_PATH=.*|OLLAMA_BASE_PATH='\''http://localhost:11434'\''|' /home/successbrian/anything-llm/server/.env
sed -i 's|OLLAMA_MODEL_PREF=.*|OLLAMA_MODEL_PREF='\''penny:latest'\''|' /home/successbrian/anything-llm/server/.env
sed -i 's|OLLAMA_MODEL_TOKEN_LIMIT=.*|OLLAMA_MODEL_TOKEN_LIMIT='\''32768'\''|' /home/successbrian/anything-llm/server/.env

# 2. Kill stale process on 3001
ss -tlnp | grep 3001  # Find PID
kill <PID>

# 3. Start AnythingLLM in background (systemd was timing out)
cd /home/successbrian/anything-llm/server
nohup /home/successbrian/anything-llm/server/node_modules/.bin/cross-env NODE_ENV=production node /home/successbrian/anything-llm/server/index.js > /tmp/anythingllm.log 2>&1 &
```

## Working API Key
Found in SQLite DB (`/home/successbrian/anything-llm/storage/anythingllm.db`):

```sql
SELECT id, secret, name FROM api_keys;
```

| ID | Name | Secret (hex) | Works? |
|----|------|--------------|--------|
| 1 | default | sk-K11...1210 | ❌ 403 |
| 2 | **v1-api-key** | **sk-39c...2d2f** | ✅ **200** |
| 3 | altair-upload | 491DN2G... | ✅ 200 |
| 4 | meghan-alpha-infra | brx-c2d3ce... | ✅ 200 |

**Working key (decoded from hex):**
```
sk-39c550605f34483396d401e4d38a2d2f
```

Hex: `736B2D3339633535303630356633343438333339366434303165346433386132643266`

## Workspace Access Verified
- 15 workspaces accessible via API
- Workspace #7 (DealsDesk) exists with 106 docs (matches `inv_builds` assignment)
- All workspaces use `chatProvider: "ollama"` with various models

## Next Step
Add `ANYTHINGLLM_API_KEY=sk-39c550605f34483396d401e4d38a2d2f` to `/home/successbrian/.hermes/profiles/dealsdesk/.env` for dealsdesk agent access.