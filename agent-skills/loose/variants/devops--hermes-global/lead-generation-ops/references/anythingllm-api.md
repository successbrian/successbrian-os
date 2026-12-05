# AnythingLLM API — Document Upload & Embedding

## Base URL

```
http://localhost:3001
```

## Authentication

Bearer token from PostgreSQL `anythingllm.api_keys` table:

```bash
sudo -u postgres psql -d anythingllm -c "SELECT * FROM api_keys;"
```

Known keys (June 2026):
- `brx-f0e823115544-437ca8b9d060` — successbrian-agents (primary)
- `VBTC234-NV6MSC0-HSR4AY6-H59G68H` — nova-vibe-key

## Endpoints

### Upload Document

```
POST /api/v1/document/upload
Content-Type: multipart/form-data
Authorization: Bearer <key>
```

**Form fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `file` | yes | The file to upload (use `-F "file=@/path/to/doc.md"`) |
| `addToWorkspaces` | no | Comma-separated workspace slugs to attach to |

**Example:**

```bash
curl -s -X POST "http://localhost:3001/api/v1/document/upload" \
  -H "Authorization: Bearer brx-f0e823115544-437ca8b9d060" \
  -F "file=@/tmp/my-findings.md" \
  -F "addToWorkspaces=infrastructure-and-nodes,oliabo-campaign"
```

**Response:** JSON with document metadata including `docId`.

### Update Workspace Embeddings

```
POST /api/v1/workspace/<slug>/update-embeddings
Content-Type: application/json
Authorization: Bearer <key>
Body: {}
```

**Example:**

```bash
curl -s -X POST "http://localhost:3001/api/v1/workspace/infrastructure-and-nodes/update-embeddings" \
  -H "Authorization: Bearer brx-f0e823115544-437ca8b9d060" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Must be called after upload** — without this, the document exists in the workspace's document list but is not vectorized for RAG search.

## Workspace Slug Mapping

| Workspace Name | Slug | ID | Content Type |
|----------------|------|----|-------------|
| Infrastructure & Nodes | `infrastructure-and-nodes` | 4 | Node configs, tool installs, IP tables, hardware |
| Oliabo Campaign | `oliabo-campaign` | 3 | Lead campaign docs, funnel, outreach, email sequences |
| Ecosystem Policies & SOP | `ecosystem-policies-and-sop` | 51 | Cross-cutting processes, agent SOPs, governance |

## Workflow Pattern

```mermaid
flowchart LR
    A[Write .md findings] --> B[Upload via API]
    B --> C[Assign to workspaces]
    C --> D[update-embeddings]
    D --> E[RAG-ready in workspaces]
```

## Pitfalls

- **Don't forget `update-embeddings`.** Without it the document is stored but not vectorized — it won't show up in RAG queries.
- **File must exist locally.** The API reads from the filesystem, not stdin. Write to `/tmp/` first.
- **Slug vs ID.** The upload endpoint uses **slugs** in `addToWorkspaces` (not numeric IDs). The update-embeddings endpoint also uses slugs in the URL path.
- **Auth header format.** Must be `Bearer <key>` — no `Token` prefix.
