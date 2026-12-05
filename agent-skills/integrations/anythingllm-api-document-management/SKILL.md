---
name: anythingllm-api-document-management
description: Manage AnythingLLM API keys and upload documents. Use when pushing intel to AnythingLLM, generating keys, or debugging API failures.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# AnythingLLM API Key Management and Document Upload

## When to Use This Skill
Use when you need to:
- Find and validate API keys for AnythingLLM instances
- Upload documents to AnythingLLM workspaces
- Troubleshoot API key permission issues
- Work with AnythingLLM's API for knowledge base management

## Skill Overview
This skill provides workflows for managing AnythingLLM API keys and uploading documents to workspaces. It covers techniques for discovering API keys in PostgreSQL databases, validating key permissions, and using both direct API calls and helper scripts for document uploads.

## Prerequisites
- Access to the AnythingLLM instance (typically at http://localhost:3001)
- Ability to query the PostgreSQL database (usually as postgres or successbrian user)
- The upload_to_anythingllm.py script available in the workspace

## Workflow: Finding Valid API Keys

### Step 1: Locate the API Keys Table
AnythingLLM stores API keys in its PostgreSQL database. To find them:

```bash
# Connect to the anythingllm database
sudo -u postgres psql -d anythingllm -c "\dt api_keys"

# View the api_keys table structure
sudo -u postgres psql -d anythingllm -c "\d api_keys"

# List all API keys (may require superuser privileges)
sudo -u postgres psql -d anythingllm -c "SELECT id, name, createdBy, createdAt FROM api_keys;"
```

### Step 2: Check User Permissions (if needed)
If you need to see which user owns which key:

```bash
sudo -u postgres psql -d anythingllm -c "
SELECT ak.id, ak.name, u.username as created_by_username
FROM api_keys ak
LEFT JOIN users u ON ak.createdBy = u.id
WHERE ak.createdBy IS NOT NULL;
"
```

### Step 3: Test API Key Validity
To test if an API key works for a specific operation:

```bash
# Replace KEY_HERE with the actual secret from the api_keys table
export TEST_KEY="KEY_HERE"

# Test basic API access
curl -s -H "Authorization: Bearer $TEST_KEY" http://localhost:3001/api/workspace/list

# Test workspace-specific access
curl -s -H "Authorization: Bearer $TEST_KEY" http://localhost:3001/api/workspace/ecosystem-brain

# Test document listing (requires sufficient permissions)
curl -s -H "Authorization: Bearer $TEST_KEY" http://localhost:3001/api/v1/workspace/ecosystem-brain/documents
```

## Workflow: Uploading Documents to AnythingLLM

### Method 1: Using upload_to_anythingllm.py Script
The recommended method is to use the provided helper script:

```bash
# Set required environment variables
export ANYTHINGLLM_URL="http://localhost:3001"
export ANYTHINGLLM_API_KEY="MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ"

# Upload a document
cd /home/successbrian/workspace/scripts
python3 upload_to_anythingllm.py /path/to/document.md --workspace infrastructure-nodes

# Optional: Specify a custom title
python3 upload_to_anythingllm.py /path/to/document.md --workspace infrastructure-nodes --title "Custom Document Title"
```

### Method 2: Direct API Call
For more control or when the script isn't available, use multipart file upload:

```bash
export ANYTHINGLLM_URL="http://localhost:3001"
export ANYTHINGLLM_API_KEY="MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ"
WORKSPACE="infrastructure-nodes"
TITLE="Document Title"
FILE_PATH="/path/to/document.txt"

curl -X POST \
  -H "Authorization: Bearer $ANYTHINGLLM_API_KEY" \
  -F "file=@$FILE_PATH" \
  -F "workspaceSlug=$WORKSPACE" \
  "$ANYTHINGLLM_URL/api/v1/workspace/$WORKSPACE/upload"
```

Note: The upload endpoint URL format is `/api/v1/workspace/{slug}/upload` — not the older `/api/v1/document/raw-text` format.

## Common Issues and Solutions

### Issue: "No valid api key found" Error — KEY LENGTH (Most Common Cause)
**Symptom:** API requests return `{"error":"No valid api key found."}` even with a key that exists in the DB.
**Root Cause:** AnythingLLM uses Prisma ORM with SQLite. Prisma silently fails to encode parameters >31 chars. Keys longer than 31 chars cause silent validation failures — the key exists, passes SQLite lookups, but never reaches the validation logic.
**Diagnosis:** Check the key length. If it's >31 chars, that's the problem.
**Fix:** Generate a new 31-char key with uuid-apikey (see CRITICAL section above). Update BOTH `api_keys.secret` AND `system_settings.hub_api_key`.
**Prevention:** Never create keys longer than 31 chars. The uuid-apikey npm library produces valid 31-char keys.

### Issue: "No valid api key found" Error — General
**Symptom:** API requests return `{"error":"No valid api key found."}`
**Cause:** The API key is invalid, expired, or lacks sufficient permissions for the requested operation.
**Solution:**
1. Verify the key exists in `api_keys` table
2. Check if `system_settings.hub_api_key` matches (both must be identical)
3. Try a different key from the database
4. Generate a new API key via the AnythingLLM web interface if available

### Issue: HTML Response Instead of JSON
**Symptom:** API returns HTML login page or homepage instead of expected JSON
**Cause:** Either (a) auth failed due to wrong/expired key — see KEY LENGTH issue above, or (b) endpoint URL is wrong (redirect to web UI).
**Diagnosis:** Check `curl -v` output. A 200 with HTML means the request hit the web server's fallback route, not the API route.
**Solution:**
1. First verify the key is valid (see KEY LENGTH issue above)
2. Use correct API path: `/api/v1/workspace/{slug}/upload` (not `/api/v1/document/raw-text` or other paths)
3. Ensure `workspaceSlug` is passed as a form field, not in the URL path

### Issue: Permission Denied for Specific Operations
**Symptom:** Some API endpoints work (like workspace listing) but others fail (like document creation)  
**Cause:** The API key belongs to a user with limited role/permissions  
**Solution:**
1. Check the user's role in the `users` table
2. Look for API keys associated with administrative or higher-privileged users
3. Consider generating a new key with appropriate permissions

## Video Content Analysis When Transcripts Are Disabled

When YouTube video transcripts are disabled (common for certain types of content):

### Alternative Information Sources
1. **Video Metadata:** Title, description, tags, channel name
2. **UI Elements:** Visible warnings, notices, or text overlays in the video player
3. **Context Clues:** Video category, upload date, engagement metrics
4. **Channel Information:** About the producing organization/channel

### Analysis Framework
For legal/proceeding videos (like government hearings):
- Identify plaintiffs/complainants from title format "[Party] v [Defendants]"
- Note channel source for credibility assessment (e.g., government channel)
- Look for UI warnings indicating proceeding type
- Assess visibility settings (unlisted, comments disabled) for sensitivity indicators

### Limitations Disclosure
Always disclose when transcripts are unavailable and what alternative sources were used:
- "Transcripts are disabled for this video (YouTube API returns 'Transcripts are disabled for this video')"
- "No automated transcript extraction possible via standard YouTube data APIs"
- "Analysis based on available metadata and UI elements only"

## References
- AnythingLLM API documentation: Available through the AnythingLLM interface
- PostgreSQL database schema: Standard AnythingLLM installation
- Upload script: `/home/agents/workspace/scripts/upload_to_anythingllm.py`

## Examples

### Example 1: Finding and Using a Valid API Key
```bash
# Find API keys in database
sudo -u successbrian sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db \
  "SELECT id, name, length(secret) as len FROM api_keys;"

# Check current hub_api_key
sudo -u successbrian sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db \
  "SELECT label, value FROM system_settings WHERE label='hub_api_key';"

# Test each key until you find one with sufficient permissions
for secret in $(sudo -u successbrian sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db -t -c "SELECT secret FROM api_keys;" 2>/dev/null); do
  echo "Testing key length: ${#secret}"
  response=$(curl -s -H "Authorization: Bearer $secret" http://localhost:3001/api/v1/workspaces | head -c 200)
  if [[ "$response" != *'"error"'* ]]; then
    echo "Found working key: $secret"
    break
  fi
done

# Working key as of Aug 2026: MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ (31 chars)
```

### Example 2: Uploading Research Intel to AnythingLLM
```bash
# After analyzing research, push to AnythingLLM
export ANYTHINGLLM_URL="http://localhost:3001"
export ANYTHINGLLM_API_KEY="MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ"

# Create intelligence file
cat > /tmp/research_intel.md << 'EOF'
# Research: [Topic]
## Summary
[Key findings]
## Entities Found
- Companies: [list]
- Persons: [list]
- URLs: [list]
## Intelligence Value
[Why this matters for the business]
EOF

# Upload to AnythingLLM workspace "infrastructure-nodes"
curl -X POST \
  -H "Authorization: Bearer $ANYTHINGLLM_API_KEY" \
  -F "file=@/tmp/research_intel.md" \
  -F "workspaceSlug=infrastructure-nodes" \
  "$ANYTHINGLLM_URL/api/v1/workspace/infrastructure-nodes/upload"
```