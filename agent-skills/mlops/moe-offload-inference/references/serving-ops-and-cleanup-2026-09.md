> **DEPRECATED 2026-10-04:** DeepSeek 150B / Colibri removed from k11-alpha per Brian decision 150b-off-alpha-1004. Sonic (Qwen3.6-35B-A3B, qwen-a3b :11439) is now the default local LLM. This doc is preserved for historical reference.

# Serving operations + cleanup — worked example (2026-09-28)

Session-specific detail for the two recurring Colibri ops: diagnosing a slow/hung
serve, and removing a dropped model from a node.

## Case 1 — "no briefings" root cause was a misprovisioned serve

Symptom chain that looked like a data problem but was actually a serving problem:

1. Sunday 7pm `altair_briefing.py` called DeepSeek-150B to write the briefing →
   timed out at 1200s → 429 → no briefing file written, `briefing_items` empty.
2. Morpheus Altair (same model) then hung at its 480s HTTP timeout.

Diagnosis steps (in order):

```
ps aux | grep coli
  # PID 26824  coli serve   0.0%CPU  16MB RSS  (scheduler, idle)
  # PID 26827  deepseek_v4  107%CPU  26.7GB RSS  VmSwap 6.4GB  ← real inference
  # 107% CPU ≈ ONE core; 6.4GB swapped = memory-starved
curl -s http://127.0.0.1:8084/health
  # {"status":"ok","scheduler":{"active":1,"queued":0,"capacity":1,...}}
  # active:1 stuck = one request holding the single capacity slot
ps -o cmd= -p 26824
  # ... coli serve --model .../DeepSeek-V4-Flash-reap-150b --gpu none --ctx 65536
```

Root cause: `--gpu none` on a 150B model = CPU-only, ~0.66 tok/s, minutes of CPU
prefill per request. Not crashed — just brutally slow. Restarting would NOT fix it;
it needs GPU offload or a smaller/faster model. This one slow model was both why
briefings didn't generate AND why Morpheus hung.

Takeaway: when multiple downstream consumers "time out" at once, check the shared
model's serve flags and `/health` before debugging each consumer.

## Case 2 — removing GLM-5.3 from k11-alpha

Brian: "delete the 391G of GLM-5.3". Actual on-disk footprint was **24 GB**, not
391 GB — a prior cleanup had already deleted the full-precision download, disabled
the service, and stripped the GLM planner from `lane_orchestrate.py` + the
chunked-delegation skill. Lesson: verify actual size before reporting.

Finding the real weights (the trap: `find / -iname '*glm*'` returns hundreds of
false positives — transformers/diffusers/llama.cpp source, git refs, node_modules):

```
find /home /data /opt /srv /mnt -type f \
  \( -name '*.safetensors' -o -name '*.gguf' \) -size +1G \
  2>/dev/null -printf '%s %p\n' | sort -rn
```

What existed:

| Path | Size | Disposition |
|------|------|-------------|
| `/home/successbrian/GLM-5.3-colibri-int4-g64/` (8× ~3GB safetensors) | 24 GB | deleted |
| `.../dealsdesk/.../models--Justvugg--GLM-5.3-colibri-int4-g64` | 12K stub | deleted |
| `/etc/systemd/system/colibri-glm.service` (ExecStart pointed at an already-empty `AION-CORE/models/Colibri/GLM-5.3-...`) | — | removed + daemon-reload |

Canonical model path was discovered from the systemd `ExecStart`, not from the HF
cache (which held only a 12K snapshot stub). Verify zero usage first: telemetry log
showed `requests: 0`, `colibri-glm.service` already `inactive`/`disabled`.

Final: `df -h` went 570G → 594G free (freed ~24 GB).

## Model path locations on k11-alpha (as of 2026-09-28)

- DeepSeek V4 Flash (150B): `/home/successbrian/AION-CORE/models/DeepSeek-V4-Flash-reap-150b/` (~79G, served `:8084`, `--gpu none`)
- Other local models: `meghan-q6.gguf` (22.8G), qwen2.5-7b/14b gguf, gemma-4-12b (HF cache 23G), MiniCPM5-2B
- HF cache: `/home/successbrian/.cache/huggingface/hub/`; per-profile caches under `~/.hermes/profiles/*/home/.cache/huggingface/hub/`
