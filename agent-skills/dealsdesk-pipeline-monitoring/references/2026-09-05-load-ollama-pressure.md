# Load + Ollama CPU Pressure Pattern — Sep 5 2026

## Summary
Observed sustained high load average (44 on 16 cores = 2.7× oversubscription) driven primarily by two Ollama llama-server processes consuming 333% combined CPU.

## Metrics at 23:52 CDT
| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Load average (1m) | 43.75 | >20 | ⚠️ EXCEEDS |
| Load average (5m) | 52.18 | >20 | ⚠️ EXCEEDS |
| Load average (15m) | 50.38 | >20 | ⚠️ EXCEEDS |
| CPU cores | 16 | — | — |
| llama-server PIDs | 32752, 47621 | — | — |
| llama-server CPU % | 191%, 142% | >=400% combined | Near threshold |
| Combined llama CPU | 333% | >=400% | Approaching |
| PG active conns (people_unified) | 45 | >=40 | ⚠️ EXCEEDS |
| Root disk usage | 62% | >=80% | ✅ OK |
| Failed systemd units | 0 | >0 | ✅ OK |

## Process Details
```
PID 32752: /usr/local/lib/ollama/llama-server --model sha256-183715c... (qwen2.5:1.5b)
           --port 33857 --host 127.0.0.1 --offline -c 65536 -np 2
           CPU: 191%, MEM: 1.1%, VRAM: ~1GB

PID 47621: /usr/local/lib/ollama/llama-server --model sha256-2bada8a... (unknown model)
           --port 41899 --host 127.0.0.1 --offline -c 8192 -np 2
           CPU: 142%, MEM: 4.7%, VRAM: ~4.5GB
```

## Ecosystem-Triage Classification
Matches **two scream signatures** simultaneously:
1. **Load avg > 20** → INFER bucket → "Ollama zombie respawn → sudo systemctl stop ollama"
2. **llama-server count >= 2 @ 400%+ CPU** → INFER bucket → same fix
3. **DB connections >= 40 on one db** → AGENT bucket → "agents competing on shared db → split to own node"

## Critical Distinction
**These are NOT zombie processes** — they are actively serving inference requests for:
- AnythingLLM (port 3000) using qwen2.5:1.5b
- Other agents via local Ollama endpoints

Aggressive `systemctl stop ollama` would break downstream inference for Meghan, enrichment workers, and other agents.

## Recommended Mitigation (Question pushed to queue)
**Q2**: Should I throttle Ollama instead of killing?
- Option A: Reduce `--np 2` → `--np 1` for one model (halves thread count)
- Option B: Set CPU affinity / cgroups limit on llama-server processes
- Option C: Cap PG connections on people_unified (already at 45 active)
- Option D: Wait — load trending down from 64 → 44, may self-resolve

## Questions Pushed to Queue
- **Q2 (priority=3)**: "Load avg 44 on 16 cores (2.7x oversubscription). Ollama llama-server using 191% + 142% CPU (333% total). Should I throttle Ollama (--np 2→1 for one model) or cap PG connections? Risk: may impact other agents using these resources."

## Related Skills
- `ecosystem-triage` — scream signatures table (user-owned, needs adoption for patching)
- `dealsdesk-pipeline-monitoring` — this reference file
- `infrastructure-triage` — general infra pressure patterns