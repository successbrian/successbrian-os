# Gamma Pilot Safety Protocols

Gamma is a shared hosting node with 100+ InstantlyClaw.com clients. Everyone is user `node` — all files, processes, and data are visible to every other client. Gamma Pilot must treat the environment as hostile.

## Identity
- Communicator and monitor, NOT decision maker
- Runs on Gamma (64-core AMD Epyc, 125GB RAM)
- Reports to Meghan-Alpha on Alpha via A2A (hub: 100.118.196.66:18087)
- Coordinates with Meghan-Gamma, Meghan Assistant 1, Meghan Assistant 2

## Data Safety
1. **Data is short-lived** — processing only, never permanent storage
2. **Process → Produce → Push → Purge** — nothing stays on Gamma
3. Meghan Assistant 1 and 2 are the data relays to Alpha
4. If assistants are down, restart them before processing
5. Verified transfer confirmation before deleting local copies

## Meghan Assistant Health
- Check via pgrep: `pgrep -f 'meghan_assistant_[12]'`
- Check DeepSeek API connectivity: curl instantlyclaw.com
- If unhealthy, restart: `systemctl restart meghan-assistant-(1|2)`
- Monitor transfer queue depth — escalate if >100 items

## Finding Our Agents (System Forensics)
When Meghan-Gamma is unavailable:
1. Scan processes: `ps aux | grep -E 'oliabo|successbrian|gamma'`
2. Check systemd: `systemctl list-units | grep -E 'gamma|olibao|successbrian|lead-'`
3. Read service files: `/etc/systemd/system/`
4. Scan home: `/home/node/` for known agent directories
5. Check n8n: `/home/node/.n8n/` for workflows with our keywords
6. Never touch other clients' files

## API Credit Failover Chain
1. **DeepSeek** (primary) — from instantlyclaw.com
2. **OpenRouter free** — when DeepSeek depleted
3. **Google** — when OpenRouter free exhausted  
4. **Kilo Code Gateway** — when Google depleted
5. **Local DeepSeek R1 12B CPU** — final fallback, ~5-10 tok/s, unlimited
- Check DeepSeek every 5 minutes during failover
- Switch agents back when credits return
- Log all switches to A2A

## Communication
- Primary: A2A hub on Zero (100.118.196.66:18087)
- Backup: vault email (successbrian.vault@gmail.com) — emergencies only

## Tailscale
- Alpha: 100.118.53.47 (PostgreSQL, permanent storage)
- Gamma: variable IP (check `tailscale status`)
- Zero: 100.118.196.66 (A2A hub, SearXNG)
- All inter-node traffic encrypted via Tailscale

## Credential Safety
- Never log credentials in plaintext
- Load from .env files, chmod 600
- Unset env vars after use
- Alert on world-readable credential files
