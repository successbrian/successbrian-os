# Gamma Node Access Pattern

## Critical Rule (Jul 31, 2026)
**Gamma (100.118.196.67) blocks SSH by design. We have NEVER been able to SSH in.**
This does NOT mean Gamma is down. Do NOT report Gamma as "offline" from SSH failure.

## How to Check Gamma's Status (Indirect Only)
1. **Database queries:** Check for Gamma's task contributions in shared DBs
   ```sql
   -- Tasks with NULL worker_id may be from Gamma
   SELECT date_trunc('day', completed_at), count(*) 
   FROM people.tasks WHERE worker_id IS NULL AND completed_at > NOW() - INTERVAL '14 days'
   GROUP BY 1 ORDER BY 1 DESC;
   ```
2. **A2A Hub:** Check if Gamma is registered
   ```bash
   curl -s http://100.118.196.66:18087/ -X POST \
     -H "Content-Type: application/json" \
     -d '{"jsonrpc":"2.0","method":"message/poll","params":{"agent_id":"gamma"},"id":1}'
   ```

## Gamma vs Zero
- **Gamma (100.118.196.67):** SSH blocked — connection timeout. Never accessible.
- **Zero (100.118.196.66):** SSH open but auth fails (Permission denied). Tailscale hostname: srv1485029.tail957751.ts.net. Needs `tailscale up --ssh` on Zero side for tailscale ssh to work (Zero doesn't advertise SSH host keys).

## History
- NULL-worker MSV tasks peaked at 1,785/day (Jul 24) — possibly Gamma
- Dropped to 26/day by Jul 31 — Gamma contribution may have stopped
