---
name: anythingllm-health-monitor
description: Monitor AnythingLLM health. Prevent stale model testing.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM Health Monitor

## Purpose
Keep the AnythingLLM knowledge base healthy and aligned with live system state. This skill focuses on the **health monitoring** aspect: model health checks, database connectivity, and workspace document freshness.

## Core Principle
**Monitor against the synced truth, not a stale hardcoded list.** Health checks must read the model list from the synced KiloCode gateway config (`/home/successbrian/workspace/config/kilocode-gateway.json` → `free_models`) rather than maintaining a hardcoded model list.

## Standard Operating Procedure

### 1. Verify AnythingLLM Database Connectivity

The **correct database path** is:
```
/home/successbrian/anything-llm/server/storage/anythingllm.db
```

The path `/home/successbrian/anything-llm/storage/anythingllm.db` is a **0-byte stub** — do not use it. If you get `no such table: workspaces`, you are pointing at the wrong path.

Verification:
```bash
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db ".tables"
```
Expected tables include: `workspaces`, `workspace_documents`, `users`, `system_settings`.

### 2. Verify Workspace Exists

Before pushing a document, confirm the target workspace exists:
```bash
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db \
  "SELECT id, slug FROM workspaces WHERE slug = 'sbos-tools-services';"
```

### 3. Push Documents to Workspace

Use the standard push pattern, but **always use the correct DB path** (`server/storage/anythingllm.db`).

After pushing, verify:
1. The document row exists in `workspace_documents` with correct `workspaceId`
2. The JSON file exists on disk at `/home/successbrian/anything-llm/storage/documents/custom-documents/<docid>.json`
3. The `docId` matches the filename

### 4. Run Model Health Checks

Run the health check script:
```bash
python3 /home/agents/workspace/scripts/model-health-check.py
```

### 5. Compare Against Previous Check (Delta Analysis)

The health check output must be compared against the previous run (`model-health-previous.json`) to determine if a model **degraded**. Report to Brian **only** if there is a delta:
- New failure (OK → BAD_RESPONSE/ERROR/EXCEPTION)
- New fallback triggered
- New provider down

If all models are healthy or status is unchanged, output exactly `[SILENT]`.

### 6. Push Health Report to SBOS Tools & Services

After every health check run, push the report to the `sbos-tools-services` workspace in AnythingLLM.

## Pitfall: Health Check Tests Stale Models (Sep 17, 2026)

The `model-health-check.py` script tests a hardcoded model list that includes models now dropped or removed:
- `kwaipilot/kat-coder-pro-v2.5:free` — went paid Jul 24-27
- `tencent/hy3:free` — removed from API Aug 31
- `minimax/minimax-m3:free` — 404 (not in current free list)

These are **stale model list entries**, not health failures.

**Fix:** The health check should read from synced config (`kilocode-gateway.json` → `free_models`).

**Prevention:** Never hardcode the model list — always sync from KiloCode API first.

## Pitfall: model-health-check.py Fails in Cron (No API Key)

The script reads KiloCode API key from only `config.yaml` and `env var`. In cron, `env var` is unset, causing "No KiloCode API key found".

**Fix:** Patched `get_kilocode_key()` to also read from `.env` file.

## Related Skills
- `kilocode-model-selector` — Unified KiloCode gateway model management
- `anythingllm-knowledge-base` — Push decisions to AnythingLLM