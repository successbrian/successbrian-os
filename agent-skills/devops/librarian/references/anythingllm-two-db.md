# AnythingLLM Two-Database Situation

**Discovered:** July 22, 2026
**Status:** Active (1 instance running), 1 stale DB

## Active Instance

- **Path:** `/home/successbrian/anything-llm/server/`
- **DB:** `/home/successbrian/anything-llm/server/storage/anythingllm.db`
- **Size:** ~1MB (262 pages, 1674 file counter)
- **Port:** 3001
- **Service:** `anythingllm.service` — running since Jul 19
- **Workspaces:** 12 (CryptoStreemz, ContactFlowCRM, Real Estate, People Pipeline, GotBackup, Content & SEO, DealsDesk, Agent Ecosystem, Hardware Fleet, Personal Finance, Oliabo Campaign, Infrastructure & Nodes)
- **Documents:** ~538 workspace_document entries

## Stale Database

- **Path:** `/home/successbrian/anything-llm/storage/anythingllm.db`
- **Size:** ~495KB (121 pages, 295 file counter)
- **Purpose:** Unknown — possibly old backup, or used by the dead `anythingllm-collector.service`
- **Same schema** as active DB, but may have different content

## Dead Services (Stopped Jul 22)

| Service | Status | Why |
|---------|--------|-----|
| `housekeeper.service` | Stopped + disabled | Crash-looping — script missing at expected path |
| `anythingllm-server.service` | Stopped + disabled | Second instance crash-looping (wrong start command) |
| `anythingllm-collector.service` | Inactive (dead since Jul 14) | Never restarted |

## Gemini's Merge Recommendation (Round 3, Jul 22)

Do NOT attempt binary SQLite merge. Instead:
1. Export workspace data/documents from stale DB via AnythingLLM UI or API JSON export
2. Spin up staging instance to verify export integrity
3. Manually import verified documents into active server instance

## Hotdir (Auto-Ingestion)

- **Path:** `/home/successbrian/anything-llm/collector/hotdir/workspace-files/`
- **Purpose:** Librarian writes `ecosystem-knowledge-YYYY-MM-DD.md` here every 30min
- **AnythingLLM auto-ingests** files placed in this directory

## Knowledge Store Consolidation (Gemini Round 4)

Gemini recommended consolidating from 5 stores to 2:
1. **Postgres** (`successbrian_os` schema) — operational state, queues, outbox, tasks, logs
2. **AnythingLLM** — reference knowledge, SOPs, static documentation

Drop: loose JSON dream files, scattered metadata dumps, redundant side-files.
