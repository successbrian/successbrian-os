---
name: anythingllm-kb-audit
description: Enumerate and assess the freshness of AnythingLLM workspaces that back the SuccessBrian agent ecosystem. Use when asked "does X have its own AnythingLLM workspace?", "what intel is stacked in workspace #N/<slug>?", "is this knowledge base stale?", or for any task inspecting AnythingLLM content on K11.
---

# AnythingLLM KB Audit

The SuccessBrian ecosystem runs a single AnythingLLM instance (SQLite-backed, systemd service) that powers 11 topic-organized knowledge bases. This skill covers inspecting what each workspace holds and whether its intel is fresh — WITHOUT fighting the HTTP API.

## ⚠️ CRITICAL — Which database is live?

There are **two** AnythingLLM databases on this machine and they contain **completely different data sets** with **no overlapping document IDs**.

| Database | Location | Status | Workspace IDs | Doc Count |
|----------|----------|--------|---------------|-----------|
| **SQLite** | `/home/successbrian/anything-llm/server/storage/anythingllm.db` | **LIVE** | 1-11 | 189 |
| **PostgreSQL** | DB `anythingllm` on localhost:5432 | STALE legacy shadow | 1-6, 45-54 | 720 |

**The SQLite database is what the running server uses.** Querying Postgres will return wrong workspace IDs (e.g. Postgres says Deal Desk = id 46, but SQLite says DealsDesk = id 7), stale doc counts, and outdated data. Always quote workspace IDs from SQLite.

## History — why there are two databases
In July 2026, a migration attempt configured AnythingLLM to use Postgres, but the running instance never switched — it stayed on the original SQLite. Meanwhile, 720+ documents accumulated in the Postgres shadow from agents who queried/uploaded to the wrong DB. A merge operation (Jul 15, 2026) imported the valuable Postgres-derived docs into the correct SQLite workspaces via a Python migration script. The big raw-dump workspaces (K11-Alpha with 309 sweep logs, test with 240 ecosystem exports) were left in Postgres as historical archive.

## When to use
- "Does <agent/product> have its own AnythingLLM workspace?"
- "What intel is in workspace #N / <slug>?"
- "Is this knowledge base stale / being kept current?"
- "Did I put [topic/meeting-notes/call-summary] in AnythingLLM?"
- Auditing which workspaces the daily sweep actually feeds.

## The instance (K11)
- Service: `anythingllm-server.service` (systemd), port 3001.
- **Metadata DB: SQLite** at `/home/successbrian/anything-llm/server/storage/anythingllm.db`.
  - Access: `python3 -c "import sqlite3; conn=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db')"` or use the recipe commands in `references/introspection-recipe.md`.
  - ⚠️ **Do NOT use the PostgreSQL database `anythingllm`.** There is a Postgres DB by that name but it is a stale legacy shadow from a migration attempt that didn't stick. The running server process reads/writes SQLite only. Querying Postgres will return wrong workspace IDs, wrong doc counts, and stale data.
- Document bodies: JSON at `/home/successbrian/anything-llm/storage/documents/custom-documents/<filename>.json` or `direct-uploads/<filename>.json`. Each has a `pageContent` field.
- The Docker-based AnythingLLM is NOT the live one — the systemd node service is.

## Workspace ID quick reference (July 2026)
| ID | Name | Slug | Docs | Purpose |
|----|------|------|------|---------|
| 1 | CryptoStreemz | cryptostreemz | 3 | Crypto products |
| 2 | ContactFlowCRM | contactflowcrm | 3 | CRM pipeline |
| 3 | Real Estate | real-estate | 4 | Tax liens, mobile homes, flips |
| 4 | People Pipeline | people-pipeline | 2 | Lead flow |
| 5 | GotBackup | gotbackup | 2 | Backup affiliates |
| 6 | Content & SEO | content-seo | 2 | Blog/SEO strategy |
| **7** | **DealsDesk** | **dealsdesk** | **15** | **Grading, flipping, $995 box** |
| 8 | Agent Ecosystem | agent-ecosystem | 120 | Agent configs, SOPs, ecosystem docs |
| 9 | Hardware Fleet | hardware-fleet | 28 | Servers, nodes, infrastructure |
| 10 | Personal Finance | personal-finance | 2 | Brian's finance goals |
| 11 | Oliabo Campaign | oliabo-campaign | 8 | Oliabo MLM funnel |

## Steps (SQLite only — skip Postgres entirely)

1. **Enumerate workspaces** — quick one-liner:
   `python3 -c "import sqlite3; c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db'); [print(f'{r[0]}: {r[1]} ({r[2]})') for r in c.execute('SELECT id, name, slug FROM workspaces ORDER BY id')]"`

2. List a workspace's docs: query `workspace_documents` filtered by `"workspaceId"`. Returns `docId`, `filename`, `docpath`, `"createdAt"`.

3. Read doc content: open the JSON at the storage path (docpath field: `custom-documents/...` or `direct-uploads/...`), parse, print `pageContent`.

4. Assess freshness:
   - `"createdAt"` spread — if every doc is from one timestamp/day, it's seed-only with no live feed.
   - Month-since-last-update is a red flag. Anything earlier than the current month's 1st should be assumed untrustworthy unless verified.
   - Cross-check cited numbers against the live source DB.
   - Confirm whether the daily sweep references the workspace slug/id. If not, the KB is static.

5. **Cross-workspace search** — when user asks "did I put [topic] in AnythingLLM?" and you got zero results from filename inspection, search globally:
   `python3 -c "import sqlite3; c=sqlite3.connect('/home/successbrian/anything-llm/server/storage/anythingllm.db'); keyword = 'teams'; [print(f'[{r[0]}] {r[1][:60]} | {r[2]}') for r in c.execute('SELECT w.name, wd.filename, wd.createdAt FROM workspaces w JOIN workspace_documents wd ON w.id = wd.workspaceId WHERE LOWER(wd.filename) LIKE ? ORDER BY wd.createdAt DESC', ('%' + keyword + '%',))]"`
   If zero results, say "Not found in any workspace" — the answer is definitive. Do not keep searching.

6. **Orphan detection** — always cross-check before claiming something is in AnythingLLM. Run the orphan detection script from `references/introspection-recipe.md`. A large gap between disk file count and registered doc count means data was written to storage but never linked to a workspace.

## Conflict Detection (NEW)

Beyond freshness, scan workspace files for outdated architecture references (stale hardware, pipeline names, agent counts). See `references/conflict-detection.md` for the full protocol — current-reality checklist, scan commands, priority guidance for queuing conflicts in question_engine, and dream-file template.
## Gotchas (cost several iterations — avoid them)

- **SQLite is live, Postgres is legacy.** The running AnythingLLM server uses `/home/successbrian/anything-llm/server/storage/anythingllm.db` (SQLite). The PostgreSQL `anythingllm` database exists but is a stale shadow — its workspace IDs (1-6, 45-54) do NOT match the live SQLite IDs (1-10). Querying Postgres will give wrong answers.
- **Storage path** is `/home/successbrian/anything-llm/storage/documents/...` — NOT `.../anything-llm/server/storage/documents/...`. The `server/` segment does not exist.
- **The AnythingLLM HTTP API** uses SQLite-stored API keys (table `api_keys`). You CAN auth if you read a key from the SQLite DB. The earlier failures were using Postgres, which had different keys.
- **Writing to disk ≠ uploading.** A file saved anywhere under `/home/successbrian/` is NOT in AnythingLLM. The only way documents get into a workspace is via the AnythingLLM UI upload, the document-ingestion API, or the collector process. `scripts/` files are not workspace docs. Verify before claiming "X is in AnythingLLM."
- **Orphaned file trap.** The custom-documents directory can hold thousands of `.json` files written by scripts/pipelines that were NEVER registered in `workspace_documents`. These orphans exist on disk but are invisible to any workspace query. Always run orphan detection as a cross-check.
- **DB record count ≠ file count.** Querying `SELECT COUNT(*) FROM workspace_documents` only tells you about linked docs. Compare against `ls /home/successbrian/anything-llm/storage/documents/custom-documents/*.json | wc -l`. If the gap is large (e.g. 25 registered vs 3,600 on disk), most files are orphans.
- **Month-since-last-update is a red flag.** If a workspace's MAX(createdAt) is more than 30 days ago, the KB is stale. Anything earlier than the current month's 1st should be assumed untrustworthy unless verified.
- **Workspace IDs differ between DBs.** SQLite has id 7 = DealsDesk. Postgres has id 46 = Deal Desk. Always confirm which database you're looking at before quoting a workspace ID.
- **Stale docs propagate wrong info.** A doc that is 2+ months old may contain directives (like "we won't do DDR3") that Brian has since overridden. Always cross-check aged docs against what Brian actually says. If a directive sounds old, flag it and ask — don't repeat it as truth.

## Freshness State (Jul 15, 2026 — post-merge)

The live SQLite has **189 docs across 11 workspaces** after merging 164 valuable docs from the stale PostgreSQL shadow. See `references/workspace-inventory.md` for the full snapshot.

### Quick cheat sheet (most-asked-about workspaces)

| Want to know about… | Check Workspace ID | Slug | Docs |
|---|---|---|---|
| Deal Desk / flipping / $995 box | **7** | dealsdesk | 15 |
| Agent configs, SOPs, ecosystem policies | **8** | agent-ecosystem | 120 |
| Hardware fleet, nodes, infrastructure | **9** | hardware-fleet | 28 |
| Real estate investing (liens, mobile homes) | **3** | real-estate | 4 |

### Known data gaps
- **14× 2011 CPUs purchase** — NOT in any workspace. No inventory/purchase record exists in AnythingLLM.
- **Buy Score formula / grading engine state** — live at the API but not documented in any workspace doc.
- **Huddle schedule / meeting notes / Teams calls** — never uploaded.
- **Daily sweep results** — sweep doesn't write to AnythingLLM.

## PG → SQLite merge protocol

If you discover the two-DB split again or need to rescue orphaned docs from the Postgres shadow, see `references/pg-to-sqlite-merge-protocol.md` for the full mapping and migration approach.

## Related: Automated Health Monitoring

For ongoing automated freshness audits, cron setup, and API auth troubleshooting, see the **`anythingllm-workspace-health`** skill (class-level umbrella). It includes:
- Hourly cron template: `references/audit-cron-template.py`
- Freshness scorer: `references/freshness-scorer.py`
- Freshness scoring algorithm (0.0-1.0 based on max(createdAt) age)
- Orphan detection (disk vs DB count)
- Working API keys (SQLite only: default, v1-api-key, altair-upload, meghan-alpha-infra)

## Redis Sync Integration

**See `redis-a2a-integration` skill** for the pattern of syncing Redis topic messages to AnythingLLM workspaces. This enables:
- Real-time messages via Redis pub/sub
- Persistent storage in AnythingLLM for historical reference
- n8n automation for workflow triggering

**Sync Pattern:**
1. Agent publishes to Redis topic (e.g., `oliabo`)
2. Bridge daemon forwards to A2A hub (backward compatibility)
3. Message also written to AnythingLLM workspace via API
4. n8n workflows triggered by Redis streams

See references/introspection-recipe.md for copy-paste commands.

## Automated Health Monitoring

**See `anythingllm-workspace-health` skill** for the class-level health monitoring skill that provides:
- Hourly automated audit cron template (`references/audit-cron-template.py`)
- Freshness scoring per workspace (`references/freshness-scorer.py`)
- Orphan detection and alerting
- HTTP API auth troubleshooting with working SQLite keys

**Target state:** Cron runs hourly, emits JSON to `~/.hermes/memories/anythingllm-freshness.json`, alerts on stale workspaces (score < 0.5) or rising orphan count.
