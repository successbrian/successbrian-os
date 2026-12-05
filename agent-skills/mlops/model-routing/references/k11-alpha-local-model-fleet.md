# K11-ALPHA Local Model Fleet + model_tiers.py Routing Decision Point

Verified live 2026-09-30; routing updated 2026-10-04 (decision 150b-off-alpha-1004). This host IS `K11-ALPHA` — the local models serve on 127.0.0.1.

## Local serving (all localhost)

| Tier | Model | Server | Port | Speed | Role |
|------|-------|--------|------|-------|------|
| small | Penny — `qwen2.5-7b-instruct-q6_k` | llama-server | 11438 | ~30 t/s | easy / grunt |
| default chat | Morpheus — `qwen2.5-14b-instruct-q6_k` | llama-server | 11437 | ~7 t/s | altair default chat |
| default | Sonic — `qwen-a3b` (`Qwen3.6-35B-A3B Q6_K`, named "Sonic") | llama-server | 11439 | TBD* | default local model / heavy reasoning |
| cloud top-tier | DeepSeek V4 Pro | api.deepseek.com | — | fast | hard tasks only, fallback-only (NOT primary) — currently unavailable (balance -$0.01, checked 2026-10-04) |

*Sonic speed on the 780M Vulkan backend is not yet benchmarked — measure before quoting a t/s figure.

Probe liveness (do NOT trust `kssh` or any stale host assumption):
```bash
ss -ltnp | grep -E ':(11437|11438|11439) '
# or per-port TCP connect to 127.0.0.1
```

## Routing decision point: `tools/model_tiers.py` (successbrian-os)

- `route_for(difficulty)` → `easy`=penny_7b, `medium`=sonic, `hard`=v4pro_cloud (fallback-only; currently unavailable).
- v4pro gate is a **manual** flag: `tools/state/model-tiers.json` `{"v4pro_credits": bool}`.
  Set via `python3 model_tiers.py --v4pro available|exhausted`. Semantics = "credits are
  available", NOT "should we spend" — reflect reality, don't encode policy.
- CLI: `--status` (probes all tiers), `--route easy|medium|hard`.

## PITFALL — probe silently reporting local models as "down"

`_remote_port_open(port)` previously shelled out to a DELETED `kssh` binary (stale assumption
that "models live on a remote k11-alpha reachable only via kssh"). The exception was swallowed,
so `penny_7b` and `sonic` always read `available: false`, and `route_for("easy")` /
`route_for("medium")` returned `none_available` even with all models up on localhost.

Fixed 2026-09-30 to probe localhost directly:
```python
import socket
def _remote_port_open(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=3):
            return True
    except OSError:
        return False
```

**Lesson:** a swallowed exception inside a port probe is a *silent routing outage*, not a
"models are down" condition. Before trusting a routing decision point's availability flags,
confirm the probe actually reaches the models (check `ss -ltnp` for what's really listening).

## config.yaml ↔ SOUL.md drift (noted, NOT auto-fixed — Brian decision)

Three sources disagree; reconcile with Brian before touching routing:
- `config.yaml` `delegation.model = DeepSeek-V4-Flash-reap-150b` — STALE: 150B/Colibri removed from alpha 2026-10-04 (decision 150b-off-alpha-1004); default local model is now Sonic (`qwen-a3b`, :11439).
- SOUL.md MODEL ROUTING says delegated/background → `kilo-auto/free` with a 12-model fallback
  chain, but no `kilo` provider is configured in `config.yaml`.
- `config.yaml` `fallback_model` block is fully commented out.
- `config.yaml` `model.default = morpheus`, yet Brian runs interactive sessions on
  `deepseek-v4-pro`.
