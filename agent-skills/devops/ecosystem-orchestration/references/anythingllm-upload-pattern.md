# AnythingLLM Document Upload Pattern

## The Problem
The AnythingLLM collector runs in production mode and requires RSA-SHA256 `X-Integrity` signatures for every API request. Files placed in the hotdir are never auto-processed — the collector is a passive API, not a watcher. The server's `/workspace/:slug/upload` endpoint calls the collector but never calls `Document.addDocuments()` to link the result to the workspace or trigger vectorization.

## The Fix (applied Jul 14, 2026)
Two changes:

### 1. Upload Endpoint Fix (`server/endpoints/workspaces.js`)
The `/workspace/:slug/upload` endpoint was missing the `Document.addDocuments()` step. After `Collector.processDocument()` returns successfully, the code now:
- Gets the current workspace
- Destructures `documents` from the collector response
- Checks `isNativeEmbedder()` — calls `embedFiles()` or `Document.addDocuments()` accordingly

### 2. Collector Production Mode
The collector runs with `cross-env NODE_ENV=production node index.js`. The server's `CollectorApi` class handles signing via `CommunicationKey.sign()` using the RSA private key at `server/storage/comkey/ipc-priv.pem`. The collector verifies using the public key at the same path.

## Uploading a Doc Programmatically

```python
import urllib.request, json, uuid

API_KEY = "491DN2G-KGR4WP8-NSET7BH-GX0V6VG"
WORKSPACE = "dealsdesk"
FILEPATH = "/path/to/file.md"

with open(FILEPATH, "rb") as f:
    content = f.read()

boundary = uuid.uuid4().hex
body = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="file"; filename="{FILEPATH.split('/')[-1]}"\r\n'
    b"Content-Type: text/markdown\r\n\r\n"
    + content +
    f"\r\n--{boundary}--\r\n".encode()
)

req = urllib.request.Request(
    f"http://localhost:3001/api/workspace/{WORKSPACE}/upload",
    data=body,
    headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Authorization": f"Bearer {API_KEY}"
    },
    method="POST"
)
resp = urllib.request.urlopen(req, timeout=60)
result = json.loads(resp.read())
# result.success should be True, and the doc is now linked + vectorized
```

## Verifying Upload
```sql
SELECT filename, docId FROM workspace_documents WHERE workspaceId = 7;
SELECT COUNT(*) FROM document_vectors;
```

## Collector API Methods
| Endpoint | Purpose | Auth |
|----------|---------|------|
| GET /accepts | List supported file types | None |
| POST /process | Process a file, return docs | X-Integrity RSA signature |
| POST /parse | Parse-only (no persistence) | X-Integrity RSA signature |

## Common Failure Modes
- **"File does not exist in upload directory"** — hotdir wiped on collector restart. Copy the file to hotdir before calling the API.
- **"No valid api key found"** — use v1 API key from the `api_keys` table, passed as `Authorization: Bearer <key>`.
- **HTML response instead of JSON** — hitting the wrong endpoint path. Use `/api/workspace/:slug/upload`, not `/api/v1/workspace/:slug/upload`.
