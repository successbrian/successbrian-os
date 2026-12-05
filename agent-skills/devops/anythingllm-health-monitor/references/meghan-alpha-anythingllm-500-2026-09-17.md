# Meghan-alpha AnythingLLM 500 Error — Sep 17, 2026

## Issue
Meghan-alpha (CEO orchestrator) hitting **HTTP 500** from AnythingLLM when querying workspace `infrastructure-nodes` for memory context.

## Error Details
```
AnythingLLM query failed: HTTP Error 500: Internal Server Error
[backend] error: 404 Provider returned error Error: 404 Provider returned error
    at /home/successbrian/anything-llm/server/utils/AiProviders/genericOpenAi/index.js:221:17
    ...
[backend] info: [TokenManager] Returning existing instance for model: nvidia/nemotron-3-super-120b-a12b:free
```

## Root Cause
Workspace `infrastructure-nodes` (ID 12) configured with `chatModel: "nvidia/nemotron-3-super-120b-a12b:free"` — this model is **not available** on the configured provider (generic-openai). AnythingLLM returns 404 → 500.

## Verification
```bash
# Check workspace config
curl -s "http://localhost:3000/api/v1/workspace/infrastructure-nodes" -H "Authorization: Bearer $ANYTHING_KEY"
# Shows: "chatModel": "nvidia/nemotron-3-super-120b-a12b:free", "chatProvider": "generic-openai"

# Test chat (works because model fallback exists)
curl -s "http://localhost:3000/api/v1/workspace/infrastructure-nodes/chat" \
  -H "Authorization: Bearer $ANYTHING_KEY" \
  -d '{"message":"test","mode":"chat"}'
# Returns response (uses different model for chat)
```

## Fix Options
1. **Change workspace model** to available provider (e.g., `openai/gpt-4o-mini` or `openai/gpt-3.5-turbo`)
2. **Add model to provider** — configure generic-openai with NVIDIA endpoint
3. **Switch provider** — use `openai` provider with available models

## Impact on Meghan-alpha
- Service IS running (20h+ uptime)
- Memory context queries fail → empty context
- Continues processing with empty memory — **non-blocking**
- Does NOT cause "refusal loop" — continues heartbeating normally

## Related
- `anythingllm-health-monitor` skill: model health checks need to validate workspace model configs
- `kilocode-model-selector` skill: model availability tracking