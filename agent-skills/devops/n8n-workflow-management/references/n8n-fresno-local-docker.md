# Local Docker n8n (K11-ALPHA)

There is a **second n8n instance** running in Docker on K11-ALPHA (this machine), separate from Node Zero's bare-metal n8n:

- **Container:** `n8n-fresno` (Docker, port 5678)
- **Status:** Was DOWN as of 2026-09-16 ~22:45, restarted via `docker restart n8n-fresno`
- **Serves:** Fresno landing infrastructure (landing-live on 8091, umami-fresno on 3002)
- **NOT Node Zero:** Node Zero n8n is at 100.118.196.66, bare-metal systemd, SQLite

**Restart:** `docker restart n8n-fresno` — `systemctl restart n8n` fails (no systemd unit on K11-ALPHA).

**Verified:** 2026-09-16, `docker restart n8n-fresno` → success, `systemctl restart n8n` → "Unit n8n.service could not be found"
