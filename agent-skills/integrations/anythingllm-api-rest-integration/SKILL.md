---
name: anythingllm-api-rest-integration
description: Use when pushing intel to AnythingLLM or fixing failures.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM API REST Integration

## Context
AnythingLLM is a local RAG/LLM document ingestion platform running on K11-ALPHA at `http://localhost:3001`. It has 15 workspaces across Brian's ecosystem (CryptoStreemz, ContactFlowCRM, Real Estate, People Pipeline, GotBackup, Content & SEO, DealsDesk, Agent Ecosystem, Hardware Fleet, Personal Finance, Oliabo Campaign, Infrastructure & Nodes, Oliabo Lead Gen, Oliabo Monolith, TrafficStreemz).

## API Key Rules (CRITICAL)
- **Key MUST be ≤31 characters.** AnythingLLM uses Prisma ORM with SQLite. Prisma's parameter encoding fails silently for strings >31 chars, causing "No valid api key found" errors with NO error in application logs.
- **Original default key was 64 chars** — it caused months of "API not working" complaints. The fix was to regenerate with the `uuid-apikey` npm library.
- **Working key:** `ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK` (31 chars, stored in `api_keys.id=1` + `system_settings.hub_api_key`)
- **Previous key** `NN0RJwquJPBOFN48atuLR2banjJxz3E` was 32 chars — caused silent Prisma failures.
- **DB path:** `server/storage/anythingllm.db` (NOT `storage/anythingllm.db` — service reads from server/ subdir)
- To generate a new key: `cd /home/successbrian/anything-llm/server && node -e "const uuidAPIKey = require('uuid-apikey'); const key = uuidAPIKey.create(); console.log(key.apiKey);"`
- **Never set a key longer than 31 chars.** If you need to reset: update BOTH `api_keys.secret` AND `system_settings.hub_api_key` in the SQLite DB.

## API Base
- **URL:** `http://localhost:3001/api/v1`
- **Auth:** `Authorization: Bearer <api_key>` header
- **Workspaces endpoint:** `GET /api/v1/workspaces` — returns all 15 workspaces
- **Document ingestion:** `POST /api/v1/workspace/{slug}/documents` (see AnythingLLM docs for body format)

## Service Management
- **systemd unit:** `anythingllm.service` (enabled, auto-restart)
- **Start:** `sudo systemctl start anythingllm.service`
- **Status:** `systemctl status anythingllm.service`
- **Logs:** `journalctl -u anythingllm.service -f`
- **DB:** `/home/successbrian/anything-llm/storage/anythingllm.db` (SQLite)
- **Port:** 3000 (not 3001)

## Integration from Python (research-broadcaster, etc.)
```python
import requests

ANYTHINGLLM_KEY = "ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK"
ANYTHINGLLM_URL = "http://localhost:3000/api/v1"

def push_to_anythingllm(workspace_slug, file_path, title=None):
    """Push a document to an AnythingLLM workspace.
    Accepts .txt, .md, .pdf, .csv, .json, etc.
    Workspace is specified via addToWorkspaces form field."""
    title = title or os.path.basename(file_path)
    with open(file_path, 'rb') as f:
        files = {'file': (title, f, 'text/plain')}
        data = {'addToWorkspaces': workspace_slug}
        resp = requests.post(
            f"{ANYTHINGLLM_URL}/document/upload",
            headers={"Authorization": f"Bearer {ANYTHINGLLM_KEY}"},
            data=data,
            files=files,
            timeout=120
        )
    return resp.json()  # {"success": true, "documents": [...]}

def list_workspaces():
    resp = requests.get(
        f"{ANYTHINGLLM_URL}/workspaces",
        headers={"Authorization": f"Bearer {ANYTHINGLLM_KEY}"},
        timeout=10
    )
    return resp.json()
```

## Symptom: "No valid api key found" despite correct key
**Root cause:** Key is >31 chars. Prisma silently fails to encode the parameter.
**Fix:** Regenerate key with uuid-apikey, update both `api_keys.secret` and `system_settings.hub_api_key` in SQLite.

## Symptom: Service won't start (EADDRINUSE on port 3001)
Kill existing process: `sudo lsof -ti:3001 | xargs sudo kill -9`

## Symptom: Service starts but API returns empty responses
Check `journalctl -u anythingllm.service -f` for Ollama connectivity errors. The service uses Ollama at `http://localhost:11434` for embeddings and chat. If Ollama is down, the API may still respond but embeddings won't work.
