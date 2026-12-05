# Node Zero (srv1485029) Troubleshooting

## Session Reference: Oct 3, 2026

### Discovery

Node Zero was completely dead:
- **Ping**: timeout
- **SSH**: timeout (via `altair_nodezero` key)
- **HTTP**: 000 (connection refused on port 18087)
- **Network**: Hostinger VPS, not responding to any TCP

### Cascade Effects Observed

1. **A2A Bridge**: 3.5 months of `timed out` retries on `http://100.118.196.66:18087/`
2. **Vera Pipeline Monitor**: Running 6 days, 0 discoveries since Aug 2
3. **Enrichment Monolith**: Running 3 days, zero output
4. **Last Lyra Decision**: June 17 (3.5 months of silence)
5. **people_discovery**: 0 records ever
6. **people_people**: Last update Aug 2, 2026

### Diagnostic Steps Taken

1. Ping check → timeout
2. SSH check → timeout
3. HTTP check → 000
4. ARP check → unavailable (arp binary not in sandbox)
5. DNS lookup → no entry for srv1485029
6. /etc/hosts → no entry for srv1485029
7. Process check → Lyra processes ARE running on K11 (zombie, not productive)
8. DB check → `lyra_services` table does NOT exist in ecosystem_central
9. Vera pipeline log → empty (no recent output)
10. Enrichment status → empty

### Key Finding

The A2A bridge was silently retrying forever because Node Zero is a Hostinger VPS that needs console access to recover. This is not a software bug — it's a hardware/infrastructure failure.

### Recovery Plan

1. Access Hostinger hPanel (https://hpanel.hostinger.com)
2. Find VPS srv1485029
3. Power cycle (off → wait → on)
4. Verify SSH access
5. Restart A2A bridge
6. Restart Vera pipeline monitor
7. Verify data production resumes

### Notes

- Hostinger VPS recovery requires web console access
- Tailscale status on K11 may show Node Zero as "online" even when it's actually down (stale Tailscale state)
- Once Node Zero is back, A2A bridge will auto-recover on next retry cycle
- Vera pipeline monitor may need explicit restart if it was blocked