# Changing the AnythingLLM LLM Provider (e.g. Ollama → KiloCode generic-openai)

Changing `LLM_PROVIDER` in `server/.env` alone is NOT enough. Each workspace has a
per-workspace `chatProvider` + `chatModel` override in the `workspaces` table that WINS over
the system `.env` default. A workspace left on `chatProvider='ollama'` keeps erroring
("No Ollama Base Path was set", repeating every ~minute) even after the `.env` is fixed.
Update BOTH.

## Steps

1. **Edit `server/.env`** (generic-openai = the OpenAI-compatible provider):
   ```
   LLM_PROVIDER='generic-openai'
   GENERIC_OPEN_AI_BASE_PATH='https://kilo.ai/api/gateway'
   GENERIC_OPEN_AI_MODEL_PREF='nvidia/nemotron-3-super-120b-a12b:free'
   GENERIC_OPEN_AI_MODEL_TOKEN_LIMIT=32768
   GENERIC_OPEN_AI_API_KEY='<kilocode_api_key>'
   ```
   Remove any `OLLAMA_BASE_PATH` / `OLLAMA_MODEL_PREF` / `OLLAMA_RESPONSE_TIMEOUT` lines.

2. **Update the per-workspace override in the LIVE DB** (`server/storage/anythingllm.db`):
   ```sql
   UPDATE workspaces
   SET chatProvider='generic-openai', chatModel='nvidia/nemotron-3-super-120b-a12b:free'
   WHERE chatProvider='ollama';
   ```
   Back up the DB first (`shutil.copy2`). Workspaces with `chatProvider IS NULL` use the
   system default (fine). Workspaces with `chatProvider='ollama'` — or a mismatched
   `chatModel` like `qwen3:8b` / `qwen2.5:7b` / `openrouter/free` / `nvidia/nemotron-3-ultra-...`
   under an ollama provider — override the default and keep failing until fixed.

3. **Restart + verify**:
   ```bash
   sudo systemctl restart anythingllm.service
   journalctl -u anythingllm.service --no-pager -n 30 | grep -iE "GenericOpenAiLLM|No Ollama"
   ```
   Success = a `[GenericOpenAiLLM] Inference API: ... Model: ...` line and NO
   `No Ollama Base Path was set` error. The error repeating every ~minute is the tell that a
   workspace still has `chatProvider='ollama'` (or that you edited the wrong DB).

## Two-DB gotcha

There are TWO `anythingllm.db` files:
- `/home/successbrian/anything-llm/storage/anythingllm.db` — SMALL (~580KB), STALE. This is
  the path `STORAGE_DIR` in `server/.env` points at, but it is NOT the live DB.
- `/home/successbrian/anything-llm/server/storage/anythingllm.db` — LIVE (124MB+, has the
  real chats/vectors/workspaces). Prisma datasource is `url = "file:../storage/anythingllm.db"`
  relative to `server/prisma/`, i.e. `server/storage/`.

Always update the LIVE `server/storage/` DB. Confirm you're editing the right one by
checking the "before/after GROUP BY chatProvider" counts change, and by matching against
the DB the running node process actually reads (Prisma spawns a child query-engine process
that opens the SQLite file — `lsof -p <node>` may show nothing for it).

## Provider env-var map (generic-openai)

AnythingLLM's `getLLMProvider()` (server/utils/helpers/index.js) switches on
`process.env.LLM_PROVIDER`. For the KiloCode gateway use `generic-openai` with the
`GENERIC_OPEN_AI_*` vars above. KiloCode gateway is OpenAI-compatible at
`https://kilo.ai/api/gateway`; free models include `nvidia/nemotron-3-super-120b-a12b:free`
and `nvidia/nemotron-3-ultra-550b-a55b:free`. Prefer a PINNED model over `kilo-auto/free`
(the auto-router is the one that intermittently times out).
