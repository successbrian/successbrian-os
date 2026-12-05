# AnythingLLM Document Upload via API

## Prerequisites

- AnythingLLM running locally (default: port 3001)
- API key from the `api_keys` table in the `anythingllm` PostgreSQL database

## Getting the API Key

```bash
# View existing keys
sudo -u postgres psql -d anythingllm -c "SELECT name, secret FROM api_keys;"

# Create a new key (run from server/ directory)
cd /path/to/anything-llm/server
node -e "
const { ApiKey } = require('./models/apiKeys');
ApiKey.create(null, 'key-name').then(r => {
  if (r.apiKey) console.log('Created:', r.apiKey.secret);
  else console.log('Error:', r.error);
});
"
```

## Finding Workspace Slug

```bash
curl -s -H "Authorization: Bearer YOUR_API_KEY" http://localhost:3001/api/v1/workspaces
```

Look for the `slug` field of the target workspace (e.g., `"slug":"real-estate"`).

## Upload a Document

```python
import requests

key = "YOUR_API_KEY"
url = "http://localhost:3001/api/v1/document/upload"
headers = {"Authorization": f"Bearer {key}"}

with open("/path/to/document.md", "rb") as f:
    files = {"file": ("document.md", f, "text/markdown")}
    data = {"addToWorkspaces": "workspace-slug"}
    r = requests.post(url, headers=headers, files=files, data=data)
    print(r.json())
```

## Update Embeddings

After uploading, update embeddings so the document is searchable:

```python
import requests

key = "YOUR_API_KEY"
headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

r = requests.post(
    f"http://localhost:3001/api/v1/workspace/{slug}/update-embeddings",
    headers=headers,
    json={}
)
print(r.status_code)
```

## Pitfalls

- The `Authorization` header format is `Bearer <key>` (standard)
- Embeddings update is **required** after upload — document won't be searchable until then
- The workspace slug is the lowercase hyphenated version of the name, NOT the display name
- Files are copied to the `collector/hotdir/` directory and processed asynchronously — the endpoint returns success immediately, but the document may not appear in search for a few seconds
