---
name: infrastructure-triage/references/ollama-llama-server-zombie
description: Ollama zombie-respawn pattern — root cause, clean-kill recipe, and durable resource caps. Captured from a live K11 incident (2026-08-27) where 2× llama-server drove load to 40 and `systemctl stop ollama` alone failed to keep the service down.
---

# Ollama / llama-server Zombie Pattern (K11, 2026-08-27)

## Root cause (two-line summary)

1. **`OLLAMA_MAX_LOADED_MODELS=2`** in the env spawns TWO `llama-server` processes simultaneously, each burning 300-500% CPU.
2. **`Restart=on-failure` + `RestartSec=30`** in the systemd unit means a model that fails to load gets restarted every 30s forever, leaving the serve process alive across `systemctl stop`.

Together: a dual-process CPU burn that survives a normal `systemctl stop`.

## Pitfall — `systemctl stop ollama` is NOT enough

`systemctl stop` sends SIGTERM. When ollama is in the middle of loading a `--no-mmap` model, the SIGTERM is **blocked** and the serve process survives. You will see `inactive (dead)` in `systemctl status` but `pgrep -x ollama` will still return the PID.

**Clean-kill recipe (always do this, in this order):**

```bash
sudo systemctl stop ollama           # polite stop
sudo pkill -9 -x ollama              # kill any surviving serve process
sudo pkill -9 -x llama-server        # kill any surviving child models
sleep 2
echo "ollama: $(systemctl is-active ollama) / serve procs: $(pgrep -x ollama | wc -l) / llama procs: $(pgrep -x llama-server | wc -l)"
```

`pkill -9 -x ollama` (no `-f`) kills by exact process name — does NOT self-match the running shell. The skill's general `pkill -f` pitfall applies here too.

## Durable fix — resource caps in override.conf

Even when ollama is running intentionally, it must not be allowed to saturate the box. Pin these in `/etc/systemd/system/ollama.service.d/override.conf`:

```ini
[Service]
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_CONTEXT_LENGTH=8192"
Environment="OLLAMA_KEEP_ALIVE=5m"
Environment="OLLAMA_NUM_PARALLEL=1"
CPUQuota=200%
MemoryMax=16G
```

- `MAX_LOADED_MODELS=1` is the structural fix — eliminates the dual-process signature.
- `CPUQuota=200%` and `MemoryMax=16G` are the safety net — even if a model misbehaves, it can never drive the box back to load 40.
- `KEEP_ALIVE=5m` and `NUM_PARALLEL=1` reduce idle-time waste and concurrency spikes.

## Verify the caps are in effect

```bash
sudo systemctl daemon-reload
sudo systemctl show ollama -p CPUQuotaPerSecUSec -p MemoryMax
# CPUQuotaPerSecUSec=2s   (=200% on a single CPU-second-per-real-second basis)
# MemoryMax=17179869184   (=16G)

sudo systemctl start ollama
sleep 5
# Throttle counter — should be non-zero under load:
CGROUP=$(systemctl show ollama -p ControlGroup --value)
cat "/sys/fs/cgroup${CGROUP}/cpu.stat" | grep -E "usage_usec|nr_throttled|throttled_usec"
# usage_usec <n> | nr_throttled <n> | throttled_usec <n>
```

If `nr_throttled=0` under real load, the cgroup caps are NOT applied (likely a stale systemd unit or the override didn't reload).

## Multi-unit respawn storms (related pattern)

On K11, `ollama.service` was not the only unit restarting ollama — `ollama-cpu.service` (Restart=always, RestartSec=3) and `backup-orchestrator.service` (Wants=ollama.service) were also calling it. Stopping one let the others respawn. When ollama comes back after a clean kill, check the broader unit set:

```bash
for u in ollama ollama-cpu qwen-worker backup-orchestrator; do
  echo "$u: enabled=$(systemctl is-enabled $u 2>/dev/null) active=$(systemctl is-active $u 2>/dev/null)"
done
```

If you intend ollama to be OFF, disable AND stop all of them.

## Symptom signature to grep for

- `top` shows 2+ processes named `llama-server` at 300-500% CPU each
- Load average ≥ 30 on K11 (24-core box — 30 = ~125% per core)
- `pgrep -x ollama` returns a PID even after `systemctl stop ollama`
- `journalctl -u ollama.service --since "1 hour ago"` shows repeated `Started ollama.service` within seconds (Restart=always signature)

## Per-environment gate (Brian-locked, 2026-08-27)

Until Penny runs with two workers on **aoostar24-680m-a**, local inference is OFF fleet-wide. All ollama/llama-server units must stay `inactive + disabled`. The resource caps above remain in `override.conf` so re-enabling local inference later inherits the safety net automatically. Do NOT remove the caps when disabling ollama — they're cheap insurance.

## Related references

- `postgres-idle-connection-fix.md` — the matching DB-side durability fix
- `ecosystem-orchestration/SKILL.md` — decision_registry integration for the auto-triage radar pattern
