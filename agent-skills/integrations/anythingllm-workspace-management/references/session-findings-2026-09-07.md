# Session Findings — 2026-09-07

## Workspace State at Time of Investigation
- Total workspaces observed: 17
- `crypto-research` did not exist via API create
- After direct SQLite insert, workspace id became 18
- API list endpoint confirmed workspace creation immediately after DB insert

## Document Processor Failure Mode
- Service: `active (running)`
- API auth: works
- Workspace list/create: works
- Document upload: `500 { "success": false, "error": "Document processing API is not online. Document <name> will not be processed automatically." }`
- Implication: workspace exists and is queryable, but new documents do not get embedded automatically until the processor is back online

## Port Verification
- `ss -tlnp | grep :300` showed only port 3000 listening
- Port 3001 was confirmed dead on this host
- API calls to 3001 return connection refused

## Workspace Create Endpoint Behavior
- `POST /api/v1/workspaces` with JSON body returns `200` with HTML SPA shell
- Response body starts with `<!DOCTYPE html>`
- This is NOT a successful creation; the endpoint is effectively broken for JSON in this deployment
- Workaround: direct SQLite INSERT into `workspaces` table

## SQLite Fallback Path
- DB: `/home/successbrian/anything-llm/server/storage/anythingllm.db`
- Table: `workspaces`
- Required fields for basic creation: `name`, `slug`, `createdAt`, `lastUpdatedAt`
- Workspace appears in API responses immediately after insert
- No need to restart service
