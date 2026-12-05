# Meghan "Blind" — Empty Workspace Root Cause (missing addToWorkspaces) — Aug 25 2026

## Symptom

Meghan (`meghan-alpha-kilocode`) logs CRITICAL `AnythingLLM memory backend returning zero
context` for 20+ consecutive cycles. Her `intel_buffer` "Cycle Output" rows say "no identity,
fleet state, project data, or priorities loaded."

## Root cause — EMPTY workspace, not a key problem

Her memory workspace `Infrastructure & Nodes` (slug `infrastructure-nodes`, id 12) holds **0
documents**. It is empty because her write function never targets a workspace.

`/root/meghan_alpha_kilocode.py` → `write_memory_to_anythingllm()`:

```python
payload = {"textContent": document, "metadata": {"title": ..., "author": "meghan-alpha",
           "type": "memory", "timestamp": now}}
# POSTs to /api/v1/document/raw-text  — NO addToWorkspaces, NO workspace_id
```

The raw-text endpoint returns `success:true` + a document id even when NO workspace is targeted
— the doc lands in the `custom-documents` orphan pool and is unaddressable from any workspace
query. This is a **silent orphan, not an error**. The log line
`Memory written to AnythingLLM (doc: ?)` — note the `?` (missing doc id in the response shape)
— is the tell: the write "succeeds" every 15 min but never enters `infrastructure-nodes`.

## Verified evidence (Aug 25)

- `GET /api/v1/workspace/infrastructure-nodes` → `"documents":[]`
- chat query → `"There is no relevant information in this workspace to answer your query."` + `sources: []`
- `workspace_documents` has NO `workspaceId=12` row
- `document_vectors` newest `createdAt` = **2026-06-12** (ingestion frozen 2+ months)
- raw-text test upload returned success + a doc id, but the doc did NOT appear in workspace 12

## Fix (needs Brian approval — edits /root script)

Add `"addToWorkspaces": ["infrastructure-nodes"]` to the raw-text payload, or switch to the
workspace-scoped upload endpoint. Until then Meghan's memory queries correctly return "no
relevant information" (the workspace really is empty) and she runs without
identity/fleet/priorities.

## Related — already documented, do NOT re-litigate

- **Chat 500 on her queries** = SSE/stream mismatch at the Kilo gateway `:11436`, NOT a
  chat-model misconfig. See `references/chat-500-sse-mismatch.md`. Do NOT re-conclude "chat
  model is broken" by checking local Ollama (`:11434`) — the model name
  `nvidia/nemotron-3-ultra-550b-a55b:free` is routed through `OLLAMA_BASE_PATH=http://localhost:11436`.
- **Her key `MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ` is VALID.** Don't "fix" it.
- **"0 in outbox" is expected** — she writes to `intel_buffer`, not the Telegram outbox. The
  Aug 22 `redis_send` comment-out was an intentional spam fix by altair (was pushing an empty
  "Cycle #N decision" every 60s, ~1256/day).

## Reusable diagnostic techniques

- **Verify a RUNNING process's real env** (vs on-disk default):
  `sudo cat /proc/<PID>/environ | tr '\0' '\n' | grep -i ANYTHING`
  Compare to the unit's `Environment=` lines and the script's `os.getenv(..., default)`.
  systemd env edits need `daemon-reload` + restart before they reach a running process.
- **Postgres `anythingllm` schema is camelCase** (Sequelize): `api_keys.createdAt` /
  `lastUpdatedAt` / `createdBy` (NOT `created_at`), `workspace_documents.workspaceId` (NOT
  `workspace_id`), and `document_vectors` has **NO `title` column**. Run `\d <table>` first.
- **Key-validity delta (Aug 25):** Postgres `anythingllm` `api_keys` now holds the working
  `meghan-alpha-ceo` key (id 4, `MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ`) → **200** vs live :3001,
  while `successbrian-agents` (`brx-f0e8...`) → **403** "No valid api key found". The
  "Postgres is a stale shadow" claim may be outdated — verify any key against :3001 directly.
