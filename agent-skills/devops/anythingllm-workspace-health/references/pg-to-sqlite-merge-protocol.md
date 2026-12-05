# PG → SQLite Merge Protocol (Jul 2026)

## Situation
Two separate AnythingLLM databases with no overlapping doc IDs. SQLite is live, Postgres is stale but has valuable docs not in the live instance. Direct SQL cross-DB migration is impossible because they use different UUID naming schemes.

## Mapping (what maps where)
Postgres workspace → SQLite workspace (by name/slug, not by ID):

| PG WS | Name | → SQLite WS | Slug |
|-------|------|-------------|------|
| 46 | Deal Desk | 7 | dealsdesk |
| 47 | CryptoStreemz | 1 | cryptostreemz |
| 48 | ContactFlowCRM | 2 | contactflowcrm |
| 3 | Oliabo Campaign | 11 (new) | oliabo-campaign |
| 49 | A2A Hub | 8 | agent-ecosystem |
| 50 | SuccessBrianOS | 8 | agent-ecosystem |
| 5 | SuccessBrian Skills | 8 | agent-ecosystem |
| 6 | gamma-intel | 8 | agent-ecosystem |
| 45 | Developer Hub | 8 | agent-ecosystem |
| 51 | Ecosystem Policies & SOP | 8 | agent-ecosystem |
| 4 | Infrastructure & Nodes | 9 | hardware-fleet |
| 1 | K11-Alpha Workspace | (split/skip) | raw dumps |
| 2 | test | (split/skip) | raw dumps |

## Merge script approach
1. Read PG workspace_documents via `sudo -u postgres psql -d anythingllm`
2. For each doc, get its `docId`, `filename`, `docpath`
3. Read the JSON file from disk at `/home/successbrian/anything-llm/storage/documents/custom-documents/<filename>`
4. Insert a new row into the SQLite `workspace_documents` table with the correct `workspaceId`
5. If workspace doesn't exist in SQLite, create it first (INSERT INTO workspaces)
6. For `docpath`: point to `custom-documents/<filename>`
7. Use ISO timestamp for `createdAt`/`lastUpdatedAt`
8. Set `pinned=0, watched=0`, `metadata='{}'`

## After merge
- Restart anythingllm-server.service to reload workspace metadata
- Restart the collector process to regenerate vector embeddings
- Vector embeddings rebuild on workspace access — or from direct-uploads when the collector processes files

## Gotchas
- Some filenames in the PG DB have spaces (e.g. "TOOLS.md - Lead Pipeline SOP + System Config") which won't match the on-disk JSON filename. These need manual filename resolution.
- Some PG doc references point to files that don't exist on disk (stale references). Skip those.
- The live SQLite workspace IDs (1-11) are different from the PG IDs (1-6, 45-54). Never assume a PG ID maps to the same SQLite ID.
