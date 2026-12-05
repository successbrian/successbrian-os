# Workspace Inventory & Freshness (Jul 15, 2026 — LIVE SQLite state)

> ✅ **This inventory is from the LIVE SQLite database** at `/home/successbrian/anything-llm/server/storage/anythingllm.db` after the Jul 15 PG→SQLite merge.

## The Live ID Map

| ID | Name | Slug | Docs | Last Update | Purpose |
|----|------|------|------|-------------|---------|
| 1 | CryptoStreemz | cryptostreemz | 3 | Jul 15 (merged) | Crypto products, comp plans |
| 2 | ContactFlowCRM | contactflowcrm | 3 | Jul 15 (merged) | CRM pipeline, agent spec |
| 3 | Real Estate | real-estate | 4 | Jul 14 | Tax liens, mobile homes, flips |
| 4 | People Pipeline | people-pipeline | 2 | Jul 9-10 | Lead flow overview |
| 5 | GotBackup | gotbackup | 2 | Jul 9-10 | Backup affiliates |
| 6 | Content & SEO | content-seo | 2 | Jul 9-10 | Blog/SEO strategy |
| **7** | **DealsDesk** | **dealsdesk** | **15** | **Jul 15 (merged)** | **Grading, flipping, $995 box** |
| 8 | Agent Ecosystem | agent-ecosystem | 120 | Jul 15 (merged) | Agent configs, SOPs, ecosystem, policies |
| 9 | Hardware Fleet | hardware-fleet | 28 | Jul 15 (merged) | Servers, nodes, infrastructure |
| 10 | Personal Finance | personal-finance | 2 | Jul 9-10 | Brian's finance goals |
| 11 | Oliabo Campaign | oliabo-campaign | 8 | Jul 15 (merged) | Oliabo MLM funnel |

**Total: 189 docs across 11 workspaces**

## Key Workspace Details

### DealsDesk (id 7) — The Money Workspace
- 15 docs: original 4 SQLite docs + 11 imported from PG Deal Desk
- **PG legacy content:** DEAL_DESK_SPEC.md, deal-desk-AGENT.md, coder-AGENT.md, TASK-001.md, 6 BRIEF files (qa, marketing, ai-inference, gaming-builds, pc-builds, marketing-researcher)
- **SQLite original content:** 995-box-market-strategy.md, dealsdesk-clear-scope.md, raw-dealsdesk-overview, raw-dealsdesk-intelligence
- **Known gaps (not in any workspace):**
  - `13-14× 2011-socket CPU purchase` — NOT in Any workspace. No inventory/purchase record found in any doc.
  - Buy Score formula history/changelog
  - Grading engine current state
  - eBay Browse API integration status
  - Huddle schedule (9:30am + 5:30pm)
  - Daily sweep results
  - DealsDesk live state snapshot at `/home/successbrian/scripts/dealsdesk_live_state_2026-07-13.md`
- ⚠️ **Vector embeddings:** Only 31 of 189 docs have embeddings (rebuilt on workspace access)

### Agent Ecosystem (id 8) — Biggest, Most Diverse
- 120 docs from 7 different PG workspaces merged:
  - SuccessBrian Skills (44): agent templates, skill builders, business templates
  - gamma-intel (48): sweep logs, intel reports, ecosystem gameplan
  - A2A Hub (4): A2A protocol docs, MAVITY references
  - SuccessBrianOS (4): architecture, SOPS
  - Developer Hub (10): agent specs, briefs
  - Ecosystem Policies & SOP (13): governance, ECOSYSTEM-SOP, mavity manual
  - Also carried forward SQLite original docs (raw-agent-ecosystem-overview, etc.)
- ⚠️ This is a **catch-all** — the 120 docs could benefit from being split into sub-workspaces (Agent Configs, Ecosystem Policies, Gamma Intel, etc.)

### Hardware Fleet (id 9)
- 28 docs from PG Infrastructure & Nodes + SQLite originals
- Fleet documentation: Veriton SFF specs, VPS configs, infrastructure SOPs, component pricing database
- Contains the **Component Pricing Database (May 23, 2026)** — hardware pricing but no purchase records for the 14× 2011 CPUs

### Oliabo Campaign (id 11 — Created Jul 15)
- 8 docs from PG Oliabo Campaign
- Funnel, email sequences, trust funnel copy, outreach blueprint
- Note: This slug `oliabo-campaign` already existed in PG but had to be recreated in SQLite during the merge

## Empty / Underpopulated Workspaces
- **People Pipeline** (id 4): 2 docs — just overview + system status. No actual lead data.
- **GotBackup** (id 5): 2 docs — overview + service status. Thin.
- **Content & SEO** (id 6): 2 docs — overview + strategy. No actual SEO keyword research.
- **Personal Finance** (id 10): 2 docs — overview + goals. Not actively fed.

## Known Data Gaps (not found in any workspace)
- **14× 2011-socket CPU purchase** — searched all workspaces, all 3,600+ orphan disk files, no record found. The inventory may exist only in the Postgres ecosystem_central hardware tables, or it was never digitally recorded.
- **Teams call notes / huddle summaries** — zero documents matching "meeting", "call", "teams", or "huddle" in any workspace.
- **Buy Score formula rationale** — the formula exists at the API level but no document explains how discounts/tiers are calculated.
- **Daily sweep output** — the sweep cycle doesn't write to AnythingLLM at all.

## Orphan file gap (Jul 15, 2026)
- **DB registered:** 189 workspace_documents
- **JSON files on disk:** ~3,627 in custom-documents/
- **Gap:** ~3,400+ orphan files — written to storage but never linked to any workspace
- **Most recent orphans (July):** test-upload-fix.md (×4), 995-box-market-strategy.md (raw md), raw-cryptostreemz-comp-plan files, raw-aegeanvedaflow pillar structure
- **Root cause:** The raw email pipeline, Gemini intel dumps, and scraper scripts write .json files directly to the custom-documents directory without registering them in workspace_documents. These files are invisible to AnythingLLM queries.
- **To check an orphan's content:** `python3 -c "import json; d=json.load(open('/path/to/orphan.json')); print(d.get('pageContent','')[:500])"`

## Historical PG Shadow (for reference only)

The old PostgreSQL `anythingllm` database is still present but stale. Its data was either merged into SQLite or left as archive:
- PG had 16 workspaces (IDs 1-6, 45-54) vs SQLite's 11 (IDs 1-11)
- PG had 720 docs, 164 were valuable enough to merge; the rest (K11-Alpha workspace with 309 sweep logs, test with 240 ecosystem exports) were raw dumps left in archival backup
- PG backup at `/home/successbrian/pg_anythingllm_backup.sql`

## Common pitfalls
- **SQLite is live, Postgres is legacy.** Always verify which DB you're querying. Use the Python sqlite3 introspection commands, not `sudo -u postgres psql -d anythingllm`.
- **Workspace IDs differ between DBs.** SQLite id 7 = DealsDesk. Postgres id 46 = Deal Desk. Same concept, completely different ID.
- **"Did I put X in AnythingLLM?"** — Search all workspace filenames first. If zero results, say so definitively. Don't keep searching or imply it might exist elsewhere. The user gets frustrated when you give wrong numbers.
- **Writing a file to disk ≠ uploaded to workspace.** The file must also be registered in workspace_documents. A file sitting in storage with no DB entry is invisible to any query. This was the root cause of the Jul 14-15 confusion — 3,600 files on disk but only 189 visible.
- **Vectors are separate from metadata.** 31 of 189 docs have vectors. The rest will be embedded when a user chats with that workspace in the AnythingLLM UI.
- **"Raw-" prefixed docs from the email pipeline are low-value.** They were dumped automatically and contain inbox intake, not curated knowledge.
- **No workspace gets ongoing feeds.** All content was batch-uploaded. The daily sweep doesn't write to AnythingLLM. If you need fresh data in a workspace, you must set up a feed or write it manually.
