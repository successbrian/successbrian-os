# AnythingLLM Workspace Audit (Jul 12, 2026)

## Current State

- **10 workspaces:** CryptoStreemz, ContactFlowCRM, Real Estate, People Pipeline, GotBackup, Content & SEO, DealsDesk, Agent Ecosystem, Hardware Fleet, Personal Finance
- **3,617 documents** in storage, of which ~3,611 are in `storage/documents/custom-documents/`
- ~60% are from "vault email watcher" sweeps + "meghan-assist/meghan-ceo" librarian cycles (Apr-May 2026)
- Hundreds of duplicates — same doc uploaded as both `.md` and `.txt`
- Test documents (`test-doc-1.txt`, `test-doc-2.txt`, etc.) mixed with production content
- Workspace-to-document mapping is not visible from the filesystem — the vector tag linking is internal

## Documents By Source

| Source | Count | Notes |
|--------|-------|-------|
| Uploaded by user | 2,202 | ~61% |
| No source set | 1,266 | ~35% |
| Vault Email Watcher | 60 | Meghan's librarian sweeps |
| PDF uploads | 49 | Research reports |
| upload_to_anythingllm.py CLI | 12 | Scripted uploads |
| Meghan Alpha | 8 | Direct uploads |
| Gamma | 4 | Cross-node |

## Cleanup Recommendations

1. **Deduplicate by content hash** — many files are identical `.md` and `.txt` versions
2. **Remove test documents** — anything starting with `test-` or named `t1.txt`, `t2.txt`, etc.
3. **Age-based purge** — consider removing everything before June 1, 2026 (the Apr-May sweeps are stale)
4. **Workspace re-organization** — map workspaces to nodes when splitting:
   - DealsDesk + Hardware Fleet → Gamma (hardware node)
   - Real Estate → Mobile Home node (new)
   - People Pipeline → Alpha (lead processing)
   - Content & SEO → Content node
   - Agent Ecosystem → Alpha (orchestration)
5. **Avoid re-uploading what's in skills/docs** — SOUL.md, USER.md, AGENTS.md, TOOLS.md, SKILL.md exist in filesystem AND in AnythingLLM. Choose one canonical source per doc type.

## API Key Access

Key stored in anythingllm.api_keys table. Get via: `sudo -u postgres psql -d anythingllm -t -A -c "SELECT secret FROM api_keys WHERE name='altair-upload';"`
Key value: `491DN2G-KGR4WP8-NSET7BH-GX0V6VG`
API base: `http://localhost:3001/api/v1`
Auth: `Authorization: Bearer *** Upload: `POST /api/v1/document/upload` with file + addToWorkspaces
Update embeddings: `POST /api/v1/workspace/{slug}/update-embeddings`
List workspaces: `GET /api/v1/workspaces`
