# Gamma Node Access — Critical Pitfall
## Learned Jul 31, 2026

**Gamma (100.118.196.67) blocks SSH by design.** We have NEVER been able to SSH into Gamma. This is intentional — tried many approaches, all fail. This does NOT mean Gamma is down.

Gamma blocks SSH but may still be:
- Running MSV scrapers
- Processing enrichment tasks
- Contributing to the pipeline

**Indirect verification methods (use these instead of SSH):**
1. Check `people_unified` database for task completions with NULL worker_id or Gamma-related worker IDs
2. Query A2A hub for Gamma agent registration
3. Check if Gamma is writing to shared databases

**Never report Gamma as "offline" or "down" based on SSH failure alone.** SSH timeout is Gamma's normal state. Use database queries to assess actual activity.

**Zero (100.118.196.66)** is different — SSH is open (port 22 responds) but authentication fails. Zero needs key setup. Tailscale SSH also blocked until Zero advertises host keys via `tailscale up --ssh`.
