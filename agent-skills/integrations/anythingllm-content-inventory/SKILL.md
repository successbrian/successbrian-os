---
name: anythingllm-content-inventory
description: Track & recover content across AnythingLLM storage layers.
version: 1.0.0
tags: [anythingllm, inventory, recovery, lancedb, vector-store, knowledge-base]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM Content Inventory & Recovery

Track every piece of content across AnythingLLM's storage layers and recover at-risk content. Solves the recurring problem that data is scattered across disk files, the LanceDB vector store, the recheck_registry, and recovered_signal/ — with no single index tying them together, so finding "what do we have and where is it" is a painful manual cross-check.

## When to use
- "Find all our data" / "where is X stored" / "is anything at risk of being lost".
- Recovering content whose source files were deleted (text survives in the vector store).
- Auditing whether content is on disk, vectorized, and tracked.

## The four stores
1. `custom-documents/*.json` — disk files (primary). Filename = `{original}-{uuid}.json`.
2. `storage/lancedb/*.lance` — 17 vector tables. Each has a `text` column (the recoverable content) + id/url/title/vector. THE recovery source.
3. `recheck_registry` (ecosystem_central) — signal tracking.
4. `recovered_signal/` + `recovered_vector_only/` — files rescued from raw-* fluff and from the vector store (264 vector-only docs), respectively. Both dirs are scanned by the inventory.

Note: `storage/vector-cache/*.json` is embeddings-only, NO text — useless for recovery.

## Workspace drift (data stored in the wrong workspace)
The `workspaces` table and the `.lance` tables DRIFT apart: deleting/renaming a workspace leaves its `.lance` table orphaned, and new workspaces often stay empty. Symptom (Sep 2026): 16 `.lance` tables but only ~6 map to a live workspace slug; 10 orphaned; 9 workspaces are empty shells. Real intel is scattered across orphans — `dealsdesk` (91K chunks, orphaned) vs `deal-desk` (59 live); `oliabo-lead-gen` (orphaned) vs `oliabo-campaign` (empty). Use `db.list_tables()['tables']` (lancedb 0.30; `table_names()` is deprecated) and cross-check against `SELECT slug FROM anythingllm.workspaces` before trusting workspace membership. Fix = reconcile: agree one taxonomy, re-home orphaned data, delete empty shells, resolve name collisions.

## The inventory table
`altair.knowledge_inventory` (ecosystem_central) — one row per canonical title. Columns: title, disk_file, disk_age_days, vector_table, vector_chunks, in_registry, registry_category, recovered_file, classification, status.

Rebuilt daily by `~/.hermes/scripts/knowledge_inventory.py` (cron `knowledge-inventory-refresh`, runs via `knowledge_inventory.sh` which execs the hermes-agent venv python so lancedb+pylance resolve).

Status flags:
- `vector_only` = in LanceDB, NOT on disk → AT RISK (recoverable)
- `disk_only` = on disk, never vectorized
- `recovered` = rescued into recovered_signal/
- `garbage` = confirmed-empty (vendor/inventory/meghan patterns)
- `untracked` = on disk, not in registry
- `ok` = on disk + in registry

```sql
SELECT * FROM altair.knowledge_inventory WHERE status='vector_only';  -- at risk
SELECT * FROM altair.knowledge_inventory WHERE status='untracked';     -- needs triage
```

## Reading the vector store (LanceDB)
Requires pylance in the hermes-agent venv (lancedb's to_lance() needs it):
```
/home/successbrian/.hermes/hermes-agent/venv/bin/python -m pip install pylance
```
```python
import lancedb
db = lancedb.connect("/home/successbrian/anything-llm/storage/lancedb")
t = db.open_table("dealsdesk")
tbl = t.to_lance().scanner().to_table()   # ALL rows
titles = tbl.column("title").to_pylist()
texts  = tbl.column("text").to_pylist()
```
No pandas needed — use pyarrow `to_pylist()`.

See references/lancedb-vector-recovery.md for the full recipe + data-landscape numbers.

## Pitfalls
- NEVER report "no intel / empty / no data" from a narrow scan (email regex, a counter). That is not reading. Extract and read the actual variable content before claiming anything is empty. (Brian: "don't tell me there's no intel when you literally didn't check.")
- `raw-*` is NOT uniformly fluff — real decisions/SOPs/directives hide under raw-* names.
- Never delete on age/pattern alone; read + capture first, default to HOLD.
- `vector-cache/` has no text; only the `.lance` tables do.
- A cron job whose prompt says "extract ONE generic concept (not domain-specific)" generates fluff, not knowledge — audit cron prompts for "generic / not-domain-specific / no domain details" instructions (the `daily-knowledge-sharing-reflection` job on oliabo-lead did exactly this, nightly).
