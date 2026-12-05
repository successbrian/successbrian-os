# KiloCode Gateway Setup for Hermes Agents

## Migration Pattern (Ollama → KiloCode)

**Trigger:** Ollama local server unavailable or model not loaded. Switch to cloud API.

**Key Differences:**
| Aspect | Ollama | KiloCode Gateway |
|--------|--------|------------------|
| Base URL | `http://127.0.0.1:11434/api/generate` | `https://api.kilo.ai/api/gateway/chat/completions` |
| Auth | None (local) | `Bearer <KILOCODE_API_KEY>` |
| Model format | `model_name:version` | `provider/model-name:version` |
| Request body | `{"prompt": "...", "system": "..."}` | `{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]}` |
| Response | `{"response": "..."}` | `{"choices": [{"message": {"content": "..."}}]}` |

## Setup Steps

1. **Create KiloCode version of script** (e.g., `meghan_alpha_kilocode.py`)
2. **Add EnvironmentFile** pointing to profile with API key:
   ```ini
   [Service]
   EnvironmentFile=/home/successbrian/.hermes/profiles/dealdsk/.env
   ```
3. **Set environment variables in service:**
   ```ini
   Environment=KILOCODE_BASE_URL=https://api.kilo.ai/api/gateway
   Environment=KILOCODE_MODEL=poolside/laguna-m.1:free
   ```
4. **Replace the query function** to use OpenAI format instead of Ollama format
5. **Install and start service:**
   ```bash
   sudo cp meghan-alpha-kilocode.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl stop meghan-alpha.service  # Old service
   sudo systemctl start meghan-alpha-kilocode.service  # New service
   ```

## Verification

Check service is alive:
```bash
sudo journalctl -u meghan-alpha-kilocode.service -f
# Look for: "KiloCode warmup response: OK" then "Cycle #N — connected to PG"
```

Check A2A hub registration:
```bash
python3 /home/successbrian/scripts/a2a_check.py
# Look for: meghan-alpha: active
```

## Reference Implementation

See `/root/meghan_alpha_kilocode.py` for the live script (root-owned `-rwx--x--x`; read via `sudo cat`/`sudo sed -n`). The `/home/successbrian/` copy referenced earlier is stale. Meghan's script calls `https://api.kilo.ai/api/gateway` DIRECTLY — it does NOT go through the local `kilo_gateway.py` proxy.

## Pitfalls

- **Bare model names → Ollama → 404.** `kilo_gateway.py` (localhost:11436, the local Ollama-compatible proxy used by AnythingLLM/qwen tasks) routes ONLY prefixes `qwen3.6/poolside/kilo-auto/openrouter/nvidia` to the Kilo API; any other name (e.g. bare `nemotron-3-ultra`) falls through to local Ollama:11434 and 404s when not loaded. Working names: `nvidia/nemotron-3-ultra-550b-a55b:free` or `kilo-auto/free` (both verified return OK). The historical "70B query failed: HTTP Error 404" is this bare-name fall-through.
- **Health surface = `/var/lib/meghan-alpha/state.json`** (`cycle`, `consecutive_errors`, `last_memory_write`) + `run_count`. Root-owned; `sudo cat`. Healthy = `cycle` advancing ~1/60s and `consecutive_errors == 0` and `last_memory_write` recent.
- **Meghan writes decisions to `intel_buffer`, NOT `successbrian_outbox` (Aug 22).** The `redis_send("Cycle #N decision")` call was commented out to stop 60s Telegram spam (~1256/day); decision text is persisted via `write_output()` → `intel_buffer` (source=`meghan-alpha`, target=`meghan-ceo`) instead. So `successbrian_outbox WHERE agent='meghan'` = 0 is a FALSE "0 decisions" alarm — check `intel_buffer` freshness + `state.json`, never the outbox.
- **Meghan's directives are orphaned downstream (no Gamma consumer).** `intel_buffer` accumulates `meghan-alpha → meghan-ceo` rows (5,755 since Aug 10, ZERO acknowledged) because there is NO `gamma`/`gamma-ceo` agent on the A2A hub (`agents/list` — 16 agents, none gamma). Her system prompt still says "13 sub-agents on Gamma (hosted server)" — that consumer doesn't exist in the live fleet. Diagnose both ends at once: `SELECT target_agent, COUNT(*) FILTER (WHERE acknowledged) acked, COUNT(*) FILTER (WHERE NOT acknowledged) unacked, MIN(created_at), MAX(created_at) FROM intel_buffer GROUP BY 1;` — target=`meghan-ceo` unacked>0 = orphaned output; target=`meghan-alpha`/`all` empty = no feed (the "Blind Meghan" state).

## Credential Sources

KILOCODE_API_KEY typically lives in:
- `~/.hermes/profiles/dealdsk/.env` — KiloCode access
- `~/.hermes/profiles/altair/.credentials.env` — other services