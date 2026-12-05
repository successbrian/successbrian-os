---
name: anythingllm-workspace-management
description: Manage AnythingLLM workspaces via API and SQLite fallback.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM Workspace Management

## Context
AnythingLLM is a local RAG/LLM document ingestion platform. Workspace management is primarily through the REST API, but the create endpoint is unreliable in some deployments. This skill covers the working path and the direct-DB fallback.

## Current Environment Notes
- **Workspace count changes over time.** Do not hardcode counts; always fetch live.
- **Port 3001 is dead on this host.** All AnythingLLM traffic goes through port 3000.
- **Document processor may be offline** even when the service is healthy. Uploads can return 500 with `"Document processing API is not online."` while workspace creation and listing still work.

## API Base
- **Service URL:** `http://localhost:3000` (NOT 3001)
- **API URL:** `http://localhost:3000/api/v1`
- **Auth:** `Authorization: Bearer <api_key>` header

## API Key Rules (CRITICAL)
- **Key MUST be ≤31 characters.** AnythingLLM uses Prisma ORM with SQLite. Prisma's parameter encoding fails silently for strings >31 chars, causing "No valid api key found" errors with NO error in application logs.
- **Working key:** `ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK` (31 chars, stored in `api_keys.id=1` + `system_settings.hub_api_key`)
- **Previous key** `NN0RJwquJPBOFN48atuLR2banjJxz3E` was 32 chars — caused silent Prisma failures.
- To generate a new key: `cd /home/successbrian/anything-llm/server && node -e "const uuidAPIKey = require('uuid-apikey'); const key = uuidAPIKey.create(); console.log(key.apiKey);"`
- **Never set a key longer than 31 chars.** If you need to reset: update BOTH `api_keys.secret` AND `system_settings.hub_api_key` in the SQLite DB.

## List Workspaces
```python
import requests

key = "ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK"
url = "http://localhost:3000/api/v1/workspaces"
headers = {"Authorization": f"Bearer {key}"}
resp = requests.get(url, headers=headers, timeout=10)
data = resp.json()
for ws in data.get("workspaces", []):
    print(ws["slug"], "|", ws["name"])
```

## Create Workspace — Preferred API Path
```python
import requests

key = "ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK"
url = "http://localhost:3000/api/v1/workspaces"
headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
payload = {"name": "Crypto Research", "slug": "crypto-research"}

resp = requests.post(url, headers=headers, json=payload, timeout=10)
print(resp.status_code, resp.text[:200])
```

**Known failure mode:** In some deployments, the create endpoint returns `200` with HTML instead of JSON. If `resp.status_code == 200` but the body starts with `<!DOCTYPE html>`, the API did not actually create the workspace. Do not retry the same call; use the SQLite fallback below.

## Workspace Creation Workaround
When the API create endpoint returns HTML, insert directly into SQLite.

**DB path:** `/home/successbrian/anything-llm/server/storage/anythingllm.db`

```bash
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db \
  "INSERT INTO workspaces (name, slug, createdAt, lastUpdatedAt) VALUES ('Crypto Research','crypto-research', datetime('now'), datetime('now'));"
```

**Verify:**
```bash
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db \
  "SELECT id, slug, name FROM workspaces WHERE slug='crypto-research';"
```

Or via API:
```python
resp = requests.get(url, headers=headers, timeout=10)
exists = any(w["slug"] == "crypto-research" for w in resp.json().get("workspaces", []))
print("crypto-research exists:", exists)
```

**Notes:**
- The SQLite fallback does not require the document processor to be online.
- After inserting, the workspace appears in API responses immediately.
- Do not retry the same API call after seeing HTML response; it will keep returning HTML.

## Upload Documents
```python
import requests

key = "ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK"
url = "http://localhost:3000/api/v1/document/upload"
headers = {"Authorization": f"Bearer {key}"}

with open("/path/to/file.md", "rb") as f:
    files = {"file": ("filename.md", f, "text/plain")}
    data = {"addToWorkspaces": "crypto-research"}
    resp = requests.post(url, headers=headers, files=files, data=data, timeout=120)
    print(resp.json())
```

**Known failure mode:** Document processing API may return `500` with `"Document processing API is not online."` If this happens, the workspace is still created and usable; ingestion just needs the processor service running.

## Push Document Directly via SQLite (verified 2026-09-09 — bypasses offline processor)

When the upload API 500s, insert the doc into the DB and write the doc JSON to
disk directly. This is the reliable path.

**CRITICAL layout gotcha (two different trees):** the live DB is
`/home/successbrian/anything-llm/server/storage/anythingllm.db`, but `server/.env`
sets `STORAGE_DIR='/home/successbrian/anything-llm/storage'` — so documents go to
`/home/successbrian/anything-llm/storage/documents/custom-documents/`, NOT under
`server/storage/documents/`. `workspace_documents.docpath` is stored RELATIVE as
`custom-documents/{filename}` (no leading slash).

Doc JSON file structure (what lives on disk):
```json
{"id": "<uuid>", "url": "file://...", "title": "...", "docAuthor": "Altair AI",
 "description": "...", "docSource": "...", "chunkSource": "...",
 "published": "9/9/2026, 11:43:00 AM", "wordCount": N, "pageContent": "FULL TEXT",
 "token_count_estimate": N}
```

Insert pattern (note: `metadata` column holds the doc JSON MINUS `pageContent`;
`docId` column is a SEPARATE uuid from the JSON's `id`):
```python
import sqlite3, json, uuid, os
DB = "/home/successbrian/anything-llm/server/storage/anythingllm.db"
DOC_DIR = "/home/successbrian/anything-llm/storage/documents/custom-documents"
doc_id = str(uuid.uuid4()); row_id = str(uuid.uuid4())
filename = f"{slug}-{doc_id}.json"
doc = {"id": doc_id, "title": title, "pageContent": body, ...}
os.makedirs(DOC_DIR, exist_ok=True)
json.dump(doc, open(f"{DOC_DIR}/{filename}", "w"))
conn = sqlite3.connect(DB); cur = conn.cursor()
cur.execute("SELECT id FROM workspaces WHERE slug=?", (slug,)); ws_id = cur.fetchone()[0]
metadata = {k: v for k, v in doc.items() if k != "pageContent"}
cur.execute("INSERT INTO workspace_documents (docId, filename, docpath, workspaceId, metadata, pinned, watched) VALUES (?,?,?,?,?,?,?)",
    (row_id, filename, f"custom-documents/{filename}", ws_id, json.dumps(metadata), 0, 0))
conn.commit()
```

## Repoint the LLM Provider (env is only the DEFAULT)

`.env` `LLM_PROVIDER` is the system default only. Each workspace carries a per-workspace override in the SQLite `workspaces` table — columns `chatProvider` + `chatModel` — that OVERRIDES the env. To fully repoint (e.g. ollama → generic-openai) update BOTH:

1. `server/.env`: `LLM_PROVIDER='generic-openai'`, `GENERIC_OPEN_AI_BASE_PATH='https://kilo.ai/api/gateway'`, `GENERIC_OPEN_AI_MODEL_PREF='<model>'`, `GENERIC_OPEN_AI_MODEL_TOKEN_LIMIT`, `GENERIC_OPEN_AI_API_KEY=<key>`.
2. Live DB `server/storage/anythingllm.db`: `UPDATE workspaces SET chatProvider='generic-openai', chatModel='<model>' WHERE chatProvider='ollama';`

A workspace left at `chatProvider='ollama'` keeps erroring `No Ollama Base Path was set` every minute even after the .env change. Then `systemctl restart anythingllm.service` and confirm via journal: `[GenericOpenAiLLM] Inference API: ... Model: ...` and no `No Ollama Base Path`. KiloCode gateway is OpenAI-compatible; pin a model (`nvidia/nemotron-3-super-120b-a12b:free`) rather than `kilo-auto/free` (flaky auto-router). See `references/change-llm-provider.md`.

## Service Management
```bash
# Status
systemctl status anythingllm.service

# Logs
journalctl -u anythingllm.service -f

# Restart if port 3001 is stuck
sudo lsof -ti:3001 | xargs sudo kill -9
```

## Workspace Naming Semantics

Treat the public product name, workspace display name, and workspace slug as three separate decisions. When the user asks whether a slug is "better," answer about the workspace identifier—not the product's marketing name.

Respect the user's slug grammar:
- Hyphens separate words inside one idea.
- Underscores can deliberately group larger ideas; for example, `ai-affiliate_jv-bonus_giveaway` groups `ai-affiliate`, `jv-bonus`, and `giveaway`.
- Do not normalize underscores to hyphens unless the user requests it or the platform rejects the slug.
- Preserve an explicitly chosen slug exactly, then query the live database to verify the stored value.

A good internal slug is descriptive and stable even when the public product name is shorter or more premium.

## Populate a New Workspace

When asked to write pertinent details into a new workspace, create a small durable knowledge set rather than a single vague note:

1. Workspace charter: purpose, scope, audience, success measures, and non-negotiables.
2. Product specification: promise, tiers, deliverables, differentiation, and quality bar.
3. Partner model: who the ideal affiliate is, what each side receives, deal structures, and red flags.
4. Capture/delivery flow: Brian-owned opt-in, double opt-in for free assets, receipt or purchase verification for paid bonuses, tracking fields, and metrics.
5. Content blueprint: training, prompts, PDFs, agent guides, and hardware-buying resources.
6. Pilot checklist: one partner, one audience, testable launch, and a decision rule based on buyer quality rather than raw lead count.

For a fresh workspace, use the verified SQLite fallback when the API returns HTML. Look up the workspace by slug instead of hardcoding its ID; write each document JSON under the live storage directory, register it in `workspace_documents`, and verify the workspace document count plus every title afterward. Do not claim ingestion is complete merely because the JSON files exist—the database registration is the source of truth.

## Pitfalls
1. **Port confusion:** Service runs on 3000; some older docs reference 3001. Always verify with `ss -tlnp | grep :300`.
2. **API returns HTML:** The create endpoint can return the SPA HTML shell with status 200. Always inspect the response body; if it starts with `<!DOCTYPE html>`, the call did not succeed.
3. **Health endpoint returns HTML:** `curl /api/health` returns 200 with the SPA HTML body, NOT JSON `{"status":"ok"}`. `grep -q "ok"` will silently fail. Use `curl -s -o /dev/null -w "%{http_code}"` and expect 200, or check `systemctl status anythingllm.service`.
4. **Document processor offline:** Uploads may fail with 500 even when the workspace exists. Check `journalctl` for Ollama connectivity issues.
5. **Key length:** >31 chars causes silent Prisma failures. Always verify key length before debugging network issues.

## References
- `references/anythingllm-schema.md` — SQLite schema for workspaces and related tables
- `references/model-health-check-push.md` — Model health check run + push to SBOS Tools & Services workflow
