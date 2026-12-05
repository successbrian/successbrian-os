# Dual Meghan CEO Processes — Sep 6 2026

## Discovery
Two distinct Meghan CEO orchestration processes running simultaneously, both writing to `successbrian_outbox` as `meghan-alpha`:

| Process | PID | Since | Model | Source |
|---------|-----|-------|-------|--------|
| `meghan_alpha.py` | 5658 | Sep 4 | Ollama `llama3.3:70b-instruct-q4_K_M` | OpenClaw/Hermes cron |
| `meghan_alpha_kilocode.py` | 36419 | Sep 5 | KiloCode Gateway `poolside/laguna-m.1:free` (Nemotron) | KiloCode Gateway |

## Impact
- **561 outbox messages/24h** (likely duplicate — both processes write same agent ID)
- Both read from `intel_buffer` + A2A + Redis inbox
- Both write CEO decisions back to `intel_buffer` and `successbrian:outbox` via Redis
- No deduplication on outbox writes — Brian receives 2x messages

## Process Details

### meghan_alpha.py (Ollama 70B)
- Systemd: `meghan-alpha.service` (PID 5658)
- 60-second heartbeat loop
- Reads: local PostgreSQL `intel_buffer` + A2A hub + Redis inbox
- Queries: local Ollama 70B (420s timeout)
- Writes: decisions → `intel_buffer` + Redis outbox
- **Idle-skip guard** (Aug 11 fix): skips 70B query when all inputs empty
- Logs to journalctl (NOT /var/log/meghan-strategist.log — stale)

### meghan_alpha_kilocode.py (KiloCode Nemotron)
- Systemd: `meghan-alpha-kilocode.service` (PID 36419) — run as root
- Modified for OpenAI-compatible API via `https://api.kilo.ai/api/gateway`
- Loads `KILOCODE_API_KEY` from Hermes credential pool (`/home/successbrian/.hermes/profiles/dealdsk/auth.json`)
- Same 60s loop, same inputs, same outputs
- Uses Redis `successbrian:outbox` / `successbrian:inbox:meghan-alpha`

## Root Cause
Intentional A/B test? Or accidental dual deployment? The `meghan-ceo-dream-cycle` skill documents the **overnight dream cycle** (2am-6am, cron-driven, OpenClaw scripts), which is a SEPARATE system from these **24/7 always-on orchestrators**.

The skill already notes:
> **`meghan-alpha.service` ≠ the dream-cycle scripts — separate always-on orchestrator.**

But it only documents the Ollama version. The KiloCode variant was deployed Sep 5 without updating the skill.

## Open Question (Pushed to Brian)
> Two Meghan CEO processes running simultaneously — intentional A/B test (Ollama 70B vs KiloCode Nemotron), or stop one? If keep both, need deduplication on outbox writes.

## Recommended Actions
1. **If A/B test:** Add `agent_id` suffix (`meghan-alpha-ollama`, `meghan-alpha-kilocode`) + deduplication logic in successbrian-svc
2. **If accidental:** Stop one (recommend keeping KiloCode — free, no local GPU load)
3. **Update skill** to document both variants explicitly

## Detection
```bash
# Check both processes
ps -fp $(pgrep -f "meghan_alpha")

# Check outbox duplication
SELECT agent, count(*), max(created_at) 
FROM successbrian_outbox 
WHERE agent = 'meghan-alpha' 
AND created_at > NOW() - INTERVAL '24 hours'
GROUP BY agent;
-- Returns 561 — likely 2x actual
```

## Related
- `meghan-ceo-dream-cycle` skill — overnight dream cycle (separate, cron-driven)
- `references/meghan-bridge-and-outbox-architecture-aug28.md` — three-stage decision flow