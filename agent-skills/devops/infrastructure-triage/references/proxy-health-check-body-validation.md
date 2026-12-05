# Proxy Health Checks: Validate the Body, Not the LISTEN State

**Incident date:** Aug 13, 2026
**System:** `kilo-gateway.service` — Ollama Cloud proxy on :11436 (Ollama-compatible gateway to free cloud LLMs).

## The Failure

Daily model scout found the proxy **bound and LISTENing** (`ss -tlnp` showed `LISTEN 2 0 0.0.0.0:11436 ... python3`), yet every request failed:

```bash
curl -s -m 20 -X POST http://localhost:11436/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"glm-5.1","messages":[{"role":"user","content":"hi"}],"max_tokens":1}'
# → HTTP 000 after 20.0s (timeout), body was a WordPress HTML page:
#   <!DOCTYPE html><html lang="en-US">... gmpg.org/xfn/11 ...</html>
```

Same result with `gemma4:31b` and `glm-5.1` — so it's the proxy, not a specific model.

## Why the monitor missed it

`model_fallback_discovery.py` (`health_check()` in `/home/agents/workspace/model_fallback_discovery.py`) probes with:

```python
req = urllib.request.Request("http://localhost:11436/v1/chat/completions", data=payload, headers=...)
urllib.request.urlopen(req, timeout=10)   # wrapped in try/except
results["ollama_cloud"] = True            # set on NO EXCEPTION
```

It only flips the provider to `False` on an **exception**. A proxy that is up but misrouted — serving an HTML landing page, or hanging on the upstream call — does NOT raise. It returns 200-with-garbage or just blocks, so `urlopen` succeeds or the exception is swallowed, and the provider is marked healthy.

**Compounding factor:** the daily scout's "Ollama Cloud count: 8" figure comes from a **static cache** (`~/.hermes/profiles/altair/ollama_cloud_models_cache.json`), not a live probe. So the report listed 8 healthy models while the backing proxy was serving a WordPress page.

## Correct diagnosis

1. `ss -tlnp | grep :11436` → LISTEN state proves the socket is bound, **nothing about correctness**.
2. Curl the actual endpoint and check the **body**:
   - `{"choices":[...]}` JSON → healthy
   - `<!DOCTYPE html>` → misrouted proxy (upstream redirect/landing page)
   - `HTTP 000` + timeout → hung proxy (upstream call never returns)
3. Either way, treat "listening but returning non-JSON" as a **DOWN** provider in any report.

## Fix

```bash
sudo systemctl restart kilo-gateway.service
# re-test the curl until it returns JSON
```

If it persists, check the service env for a **self-referential upstream** — e.g. `KILO_GATEWAY_URL=http://localhost:11436` points the proxy at itself instead of the real cloud endpoint. The local port 11436 IS the proxy; it should not be its own upstream.

## Durable lessons

- A health check that only catches exceptions is blind to "up but misrouted" states. **Validate the response body** (parse JSON, assert expected keys), not just "did the request complete without exception."
- A `LISTEN` socket and a 200 status prove nothing about correctness.
- When a monitor reports a *count* of available resources (models, queues, workers), verify whether the count came from a **live probe** or a **stale cache**. Cached counts stay green long after the live endpoint dies.
- For the model fallback chain specifically: KiloCode ✅ and local Ollama (:11434) ✅ are independent of the Ollama Cloud proxy (:11436). The chain degrades gracefully to KiloCode → local Ollama when :11436 is down.
