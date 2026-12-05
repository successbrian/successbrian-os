# Durable Infrastructure Fixes — Aug 27 2026 Session

## Summary
This session established two long-term fixes for recurring database and Ollama issues, and implemented an autonomous triage pattern that removes Brian from the execution chain for already-decided matters.

## 1. Database Fix — Idle Connection Self-Cleanup

### Root Cause
All three PostgreSQL timeout settings were `0` (disabled):
- `idle_in_transaction_session_timeout = 0` — stuck transactions hold locks forever
- `idle_session_timeout = 0` — idle connections pile up (24 idle connections killed as band-aid)
- `statement_timeout = 0` — runaway queries never get cut off

### Durable Fix (survives restart)
```sql
ALTER SYSTEM SET idle_in_transaction_session_timeout = '10min';
ALTER SYSTEM SET idle_session_timeout = '30min';
-- statement_timeout left at 0 intentionally (runway for long analytics)
```

Applied via `ALTER SYSTEM` as postgres superuser → writes to `postgresql.auto.conf`, survives restart.

### Verification
```bash
sudo -u postgres psql -c "SHOW idle_in_transaction_session_timeout;"
# Output: 10min
sudo -u postgres psql -c "SHOW idle_session_timeout;"
# Output: 30min
```

## 2. Ollama Fix — Resource Caps + Local Inference Off

### Root Cause
- `OLLAMA_MAX_LOADED_MODELS=2` in override.conf → 2 llama-server processes, each 300-500% CPU
- `Restart=on-failure` + `RestartSec=30` → respawn loop when model fails to load (`--no-mmap` OOM)
- `systemctl stop ollama` left the `ollama serve` parent process ALIVE (SIGTERM blocked during `--no-mmap` model load)

### Durable Fix (survives restart)
File: `/etc/systemd/system/ollama.service.d/override.conf`
```ini
[Service]
Environment="OLLAMA_MAX_LOADED_MODELS=1"
Environment="OLLAMA_CONTEXT_LENGTH=8192"
Environment="OLLAMA_KEEP_ALIVE=5m"
Environment="OLLAMA_NUM_PARALLEL=1"
CPUQuota=200%
MemoryMax=16G
```

### Verification
```bash
systemctl show ollama -p CPUQuotaPerSecUSec -p MemoryMax
# CPUQuotaPerSecUSec=2s (200%), MemoryMax=17179869184 (16G)
# CPU throttling confirmed active: cat /sys/fs/cgroup/system.slice/ollama.service/cpu.stat → nr_throttled > 0
```

### Local Inference Policy (Brian-locked)
**Decision recorded in `public.decision_registry`:**
- `decision_id`: `no-local-inference-until-aoostar`
- `status`: `brian-locked`
- `confidence`: 100
- Decision: No local inference runs until Penny runs 2 workers on aoostar24-680m-a. All inference routes through Kilo/OpenRouter API gateway until that milestone.

### Ollama Service State
```bash
systemctl stop ollama && sudo systemctl disable ollama
# → ollama: enabled=disabled active=inactive
# llama-server count: 0
```

## 3. Autonomous Triage Pattern

### The Pattern
```bash
# auto-triage.sh implements:
1. Query decision_registry: is this brian-locked?
2. Query knowledge_bridge (AnythingLLM): what do Brian's docs say?
3. Check live evidence: is the problem actually happening?
4. If brian-locked + evidence matches → EXECUTE autonomously (no Brian ask)
5. Otherwise → escalate to decision_registry as need-brian-confirm
```

### Scripts Created
- `scripts/auto-triage.sh` — production autonomous triage (executable, verified)
- `scripts/radar-agent-pattern.sh` — demo of multi-source query pattern

### Key Integration Points (Already Exist, Now Wired Together)
1. **Decision Registry** (Postgres) → "is this already decided?"
2. **AnythingLLM / knowledge_bridge** → "what does Brian's documentation say?"
3. **PostgreSQL stats** (`pg_stat_activity`, `pgbouncer`) → "is DB pool actually stressed?"
4. **System health** (systemd, process tree, load) → "what's actually running?"

### Why This Improves the System
- **Removes Brian from execution chain** for anything he's already decided
- **Replaces "agents asking permission" with "agents consulting shared truth"**
- **Audit trail** via `knowledge_bridge` when autonomous actions execute
- **Escalation path** when consensus isn't reached (goes to `need-brian-confirm` queue)

## Related Skills Updated
- `infrastructure-triage` → Added autonomous triage pattern section + scripts
- `ecosystem-triage` — (user-owned, needs `hermes curator adopt` to patch)
- `decision-registry` — (user-owned, already has governance model documented)
- `sbos-autonomous-monitor` — complementary 5-min monitor with 6 health checks + auto-fixes

## Verification Commands
```bash
# Verify DB timeouts
sudo -u postgres psql -c "SHOW idle_in_transaction_session_timeout; SHOW idle_session_timeout;"

# Verify Ollama caps
systemctl show ollama -p CPUQuotaPerSecUSec -p MemoryMax
cat /sys/fs/cgroup/system.slice/ollama.service/cpu.stat | grep throttled

# Verify local inference off
systemctl is-enabled ollama && systemctl is-active ollama
pgrep -x llama-server | wc -l

# Run autonomous triage
bash /home/successbrian/.hermes/profiles/altair/skills/devops/infrastructure-triage/scripts/auto-triage.sh

# Run demo radar
bash /home/successbrian/.hermes/profiles/altair/skills/devops/infrastructure-triage/scripts/radar-agent-pattern.sh
```