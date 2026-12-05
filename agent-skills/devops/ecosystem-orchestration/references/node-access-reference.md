# Node Access Reference (Jul 31, 2026)

## Alpha (K11-Alpha)
- Tailscale IP: 100.118.53.47
- Local IPs: 10.0.0.81 (eno1), 10.0.0.229 (wlp4s0)
- This is the primary compute node. SSH works locally.

## Zero (Hostinger VPS)
- IP: 100.118.196.66
- Tailscale hostname: srv1485029.tail957751.ts.net
- SSH: Reachable on port 22 but authentication fails (publickey,password)
- Tailscale SSH: Host key advertised by coordination server doesn't match — Zero needs `tailscale up --ssh` configured
- Services accessible: A2A hub (port 18087), SearXNG (port 8888)
- Do NOT report Zero as "offline" just because SSH fails

## Gamma
- IP: 100.118.196.67
- SSH: BLOCKED by design. Connection times out. We have NEVER been able to SSH into Gamma.
- This does NOT mean Gamma is down. Use indirect checks: DB queries, task completion patterns.
- Never report Gamma as "offline" from SSH failure alone.

## Verification Methods (when SSH blocked)
1. Check shared databases for node contributions
2. A2A hub registration (if node runs agents)
3. Task completion patterns with worker_id attribution
4. Pipeline metrics showing multi-node throughput
