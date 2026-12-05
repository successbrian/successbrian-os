# standalone-llama-server-zombie-fix.md

**Session:** 2026-08-29 05:30–05:55 UTC
**Trigger:** DealsDesk llama-server consuming 391% CPU for 5+ hours

## The Problem

Two fundamentally different llama-server zombie patterns exist. The existing `ollama-service-management` skill and `references/ollama-llama-server-zombie.md` cover Pattern B (systemd-managed respawn loop). This covers **Pattern A** — standalone llama-server processes started directly by a profile's Hermes gateway.

## Pattern A: Standalone llama-server — KILL IS SAFE

### Symptom
- `ps aux` shows `llama-server` with a profile-specific port: `--port 42593` or `--port 44503`
- NOT the default `:11434`
- Parent process is `ollama` daemon (connecting to it), NOT `systemd`
- One such process at 300–400% CPU, load average 33–41
- Service using it (DealsDesk) continues to run normally

### Diagnosis Commands
```bash
# Identify all llama-server processes and their ports
ps aux | grep llama-server

# Confirm it's standalone (not systemd-managed) — check parent
ss -tnp | grep 42593
# Expected: ESTAB connection from ollama PID → llama-server PID
# NOT from systemd or a PID 1 process

# Check which profile owns it
ls /home/successbrian/.hermes/profiles/dealsdesk/home/.ollama/
```

### Fix
```bash
sudo kill -9 <pid>
```

**`kill -9` IS safe here** — standalone llama-server processes do NOT respawn from systemd. The parent `ollama` daemon on port 11434 reconnects gracefully when the next request comes in.

### Verification
```bash
# Confirm process is gone
pgrep -f "llama-server.*42593"  # should return nothing

# Confirm the consumer service is still running
systemctl status dealsdesk-agent  # should be active

# Check consumer logs for continued operation
journalctl -u dealsdesk-agent -n 10 --no-pager
```

### Outcome (Aug 29 2026)
- PID 7132 (port 42593, dealsdesk profile): 391% CPU → eliminated
- DealsDesk agent: continued Cycles 241–243 without interruption
- System load: 41 → 33 within minutes

## Pattern B: ollama systemd service — STOP IS REQUIRED

See `references/ollama-llama-server-zombie.md` for the clean-kill recipe (stop + pkill -9 + pkill -9 llama-server, in order).

### Key Distinction

| | Pattern A | Pattern B |
|--|-----------|----------|
| Port | `--port 42593` / `--port 44503` (profile-specific) | default `:11434` |
| Parent | `ollama` daemon (port 11434) | `systemd` (PID 1) |
| Kill safety | `kill -9` SAFE — no respawn | `kill -9` FAILS — systemd respawns |
| Fix | `sudo kill -9 <pid>` | `sudo systemctl stop ollama` + pkill |

## Ollama Inference Performance — Separate Issue

Even after fixing the zombie CPU issue, Ollama inference on port 11434 takes ~70 seconds for even tiny prompts (`curl -X POST http://127.0.0.1:11434/api/generate -d '{"model":"qwen2.5:1.5b","prompt":"hi","stream":false}'` times out at 70s). This affects Meghan's AnythingLLM queries (which route through Ollama at 11434).

**The slowness is NOT fixed by killing the zombie** — it's a separate performance issue with qwen2.5:1.5b inference on this hardware under load. Options:
1. Investigate why qwen2.5:1.5b takes 70s (GPU utilization, memory pressure)
2. Increase Meghan's query timeout further (already increased 60s → 120s)
3. Switch to a faster/smaller model
