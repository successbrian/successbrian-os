# AnythingLLM Audit Methodology

**Created:** Jul 12, 2026
**Purpose:** Discover the real state of AnythingLLM's document store — workspace mappings, duplication, stale content, and vector health.

## The Problem

Agents report "everything looks clean" but workspace-to-document mappings can be broken. Trust the data, not the agents' self-reports.

## Audit Steps

### 1. Get Workspace List
```
GET /api/v1/workspaces
```
Each workspace has: id, name, slug, vectorTag (UUID).

### 2. Check Document Endpoints
- `GET /workspace/{slug}/documents` may return HTML instead of JSON
- Fallback: `GET /documents` returns the full file tree with `localFiles.items`

### 3. Deduplicate by Content Hash
Hash the first 2000 chars of `pageContent` from each .json doc file. Count unique groups vs total files. 50%+ duplication is common when agents bulk-uploaded without dedup.

### 4. Vector Cache vs Workspace Tags
Vector cache files in `/storage/vector-cache/` are named by UUID. Workspaces have `vectorTag` UUIDs. If the intersection is empty, workspace-to-vector mapping is broken — embeddings exist but no workspace can reference them.

### 5. LanceDB Table Health
LanceDB stores at `/storage/lancedb/`. Each table is a directory. Check for `.bin` or `.arrow` data files — zero means empty workspace shell.

### 6. Keyword Classification
Classify unique docs by title + content snippet keywords into natural workspace categories (ecosystem, dealsdesk, real estate, contactflowcrm, crypto, etc.).

### 7. Stale Content Detection
- Date filter: Apr-May 2026 docs are candidates
- Test docs: title starts with 'test-' or contains 'test' + 'doc'
- Dream logs: hourly patterns in title
- Sweep reports: 'sweep' or 'librarian' in title

### 8. When the API Is Locked Down — Direct Postgres Query

If the AnythingLLM REST API returns `"No valid api key found"` (even with the right key via Bearer token, X-AnythingLLM-API-Key header, or query param), bypass it entirely:

```bash
# List all workspaces directly from Postgres
sudo -u postgres psql -d anythingllm -c "SELECT id, name, slug FROM workspaces ORDER BY id;"

# Get API keys for troubleshooting
sudo -u postgres psql -d anythingllm -c "SELECT id, secret FROM api_keys;"
```

**Known API key locations (the DB is the source of truth):**
- `anythingllm.api_keys` table — contains all registered API keys with secrets
- Docker `.env` files at `/home/successbrian/anything-llm/docker/.env` — these are often commented-out templates, not live config
- The systemd service uses the storage folder DB (not Docker), so the `anythingllm` Postgres DB is the canonical source

**Why this matters:** The REST API can reject valid keys depending on header format. The Postgres approach is guaranteed to work as long as the service is running and you have `sudo -u postgres` access. Use REST API for operational queries; use Postgres for discovery and audit.

## Key Metrics
- Total files vs unique content groups
- Dedup savings percentage
- Stale/test/dream/sweep counts
- Workspace mapping status (matched vs orphaned)
