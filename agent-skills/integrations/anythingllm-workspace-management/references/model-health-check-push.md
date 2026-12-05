# Model Health Check Push to AnythingLLM

## Workflow
Recurring model health check (`/home/agents/workspace/scripts/model-health-check.py`) produces results at `/home/agents/workspace/config/model-health.json`. Push summary to SBOS Tools & Services workspace.

## Steps
1. Run health check script
2. Compare current results with `/home/agents/workspace/config/model-health-previous.json` to detect degradations
3. Build markdown report from health JSON
4. Push to AnythingLLM via SQLite direct insert (bypasses API when needed)

## Degradation Detection
- **No degradation:** model went OK→ERROR/BAD, or latency doubled+ on non-OK model
- **Improvement:** model went BAD→OK (report silently)
- If no degradation → respond `[SILENT]` to Brian; do not report stable status

## Push Pattern (SQLite direct)
```python
import sqlite3, json, shutil
DB = "/home/successbrian/anything-llm/server/storage/anythingllm.db"
SLUG = "sbos-tools-services"
# 1. Build doc JSON from model-health.json
# 2. INSERT INTO workspace_documents (docId, filename, docpath, workspaceId, metadata, pinned, watched)
# 3. shutil.copy doc JSON to /home/successbrian/anything-llm/storage/documents/custom-documents/
```

## Notes
- Health endpoint returns HTML, not JSON — check via `systemctl status anythingllm.service` or `curl -s -o /dev/null -w "%{http_code}"`
- DB at `server/storage/anythingllm.db`, documents at `storage/documents/custom-documents/`
- Doc ID pattern: `model-health-{YYYYMMDD}-{HHMM}`