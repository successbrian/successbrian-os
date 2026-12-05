# AnythingLLM Health Check & API Debug

## Health Check Is Unreliable
`/api/health` returns HTML (SPA shell) with HTTP 200, not JSON `{"status":"ok"}`.
The `curl -s ... | grep -q "ok"` pattern always reads DOWN.

**Use instead:**
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/api/health
# Expect 200 if server is up (regardless of body)
ps aux | grep anything-llm | grep -v grep  # process check
```

**If server is unresponsive:**
```bash
sudo systemctl restart anythingllm
sleep 5
# Verify: journalctl -u anythingllm.service --no-pager -n 10
```

## DB Path Correction
`/home/successbrian/anything-llm/storage/anythingllm.db` is a **0-byte stub**.
The real database: `/home/successbrian/anything-llm/server/storage/anythingllm.db` (100MB+).

Any script, skill, or documentation referencing the stub path is wrong.

## When API Returns HTML (All Endpoints)
If ALL API endpoints return HTML instead of JSON:
1. Check `ps aux | grep anything-llm` — process may be running but backend stuck
2. Check `journalctl -u anythingllm.service --no-pager -n 20` for errors
3. If node processes exist but API is unresponsive: `sudo systemctl restart anythingllm`
4. Direct SQLite inserts bypass the API entirely for document pushes

## Session: 2026-09-17
- Model health check: 1/15 OK (nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free)
- 14/15 models failing (404s for removed models, 402 for paid routers, BAD_RESPONSE for some nemotron)
- No degradation from previous check (0/15 → 1/15 OK was an improvement)
- AnythingLLM API returned HTML for all endpoints; restart resolved; direct SQLite push confirmed working
