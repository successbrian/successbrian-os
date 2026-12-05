---
name: sbos-autonomous-executor
description: SBOS daemon that auto-resolves issues via DB triggers.
tags: [sbos, tasks, executor, auto-resolve, triggers]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Autonomous Executor

Self-healing SBOS task daemon — polls `successbrian_os.tasks`, executes work, auto-resolves linked `altair.issues` entries via PostgreSQL trigger.

## How It Works

1. Polls `successbrian_os.tasks` every 30s, max 3 tasks/cycle
2. **Prioritizes TKT-tagged tasks** (trouble tickets from `altair.issues`)
3. Routes by title keyword to appropriate executor
4. Marks task `completed` → trigger auto-resolves linked issue

## Task → Issue Linking

Tasks link to issues via `LINKED_ISSUE: TKT-XXX` in task description. When task status changes to `completed`, trigger fires:

```sql
CREATE FUNCTION altair.resolve_issue_when_task_completes() RETURNS TRIGGER AS $$
BEGIN
  IF NEW.status = 'completed' AND OLD.status != 'completed' THEN
    UPDATE altair.issues SET status='resolved', resolved_at=NOW(), resolved_by=NEW.assigned_to,
      resolution_notes='Auto-resolved via SBOS task completion: ' || NEW.title, resolved_task_id=NEW.id
    WHERE issue_id = (SELECT regexp_match(NEW.description, 'LINKED_ISSUE: (TKT-[0-9]+)'))[1];
  END IF;
  RETURN NEW;
END; $$ LANGUAGE plpgsql;
CREATE TRIGGER resolve_issue_trigger AFTER UPDATE ON successbrian_os.tasks FOR EACH ROW EXECUTE FUNCTION altair.resolve_issue_when_task_completes();
```

## Config Drift — Forced Remediation

Service restarts (especially via `systemctl restart` on gateway services) can REVERT config.yaml to forbidden model settings (kilo-auto/free, ollama). When verifying executor health, ALWAYS check:

```bash
for p in enrichment-people oliabo-drjerry-zoom oliabo-followup vera altair; do
  V=$(grep -c "kilo-auto/free\|ollama" /home/successbrian/.hermes/profiles/$p/config.yaml 2>/dev/null)
  echo "$p: $V violations"
done
```

If violations exist, **direct file write** the correct config (do NOT use `systemctl set-environment` — it does NOT persist across service restarts for Hermes profiles; configs are loaded from disk, not env vars):

```python
python3 -c "
content = '''model:
  default: nvidia/nemotron-3-ultra-550b-a55b:free
  free_fallbacks:
    - nvidia/nemotron-3-super-120b-a12b:free
    - openai/step-3.7-flash:free
    - bing/ling-3.0-flash-vl:free
provider:
  default: hermes
  force_fallback_on_error: true
  no_model: fallback
commands:
  require_confirmation: false
  blocked:
    - exec
    - task-stop
    - session-update
'''
with open('/home/successbrian/.hermes/profiles/PROFILE/config.yaml', 'w') as f:
    f.write(content)
"
```

## PgBouncer Enforcement

PgBouncer (port 6432) is the primary DB gateway. Direct port 5432 connections bypass PgBouncer and cause load spikes. When discovering processes connecting directly to 5432:

1. Fix the process config (DB_DSN, psql -h, or service env) to use port 6432
2. For services using `psql -h /var/run/postgresql` (Unix socket = port 5432), change to `psql -h 127.0.0.1 -p 6432`
3. For hardcoded `host=localhost port=5432`, change to `host=127.0.0.1 port=6432`
4. Add `PGPORT=6432 PGHOST=127.0.0.1` to ALL systemd service files for persistence:
   ```bash
   sudo sed -i '/^Environment=/s/$/ PGPORT=6432 PGHOST=127.0.0.1/' /etc/systemd/system/SERVICE.service
   sudo systemctl daemon-reload
   ```
5. If services resist (e.g., MSV scrapers using their own DB_DSN constant), fix the code directly AND set PGPORT in the service Environment block so any subprocess inherits it
6. As last resort, REVOKE CONNECT on the database from PUBLIC and GRANT only to known users to force PgBouncer routing

## Known Direct-Connection Sources (Sep 12 2026)

These processes/services historically bypassed PgBouncer; verify they use 6432 after any service restart:
- MSV scrapers (`msv-scraper@*`) — fixed via DB_DSN in code + PGPORT env
- MSV workers (`msv-worker@*`) — fixed `psql -h /var/run/postgresql` → `psql -h 127.0.0.1 -p 6432`
- `successbrian-svc` — fixed port=5432 → port=6432
- `aggregator.py` — fixed `"host": "localhost"` → `"host": "127.0.0.1", "port": 6432`
- Hermes gateways — fixed via PGPORT env in systemd units

## Running State (Sep 12, 2026)

- 15/15 TKT tasks completed, 15/15 issues resolved
- PgBouncer: 49 clients, 35 servers via PgBouncer (port 6432); ~24 direct 5432 (transient/cron only)
- Systemd: `sbos-autonomous-executor.service` ACTIVE
- Script: `/home/successbrian/scripts/sbos_autonomous_executor.py` (v2 — TKT-prioritized, 3 tasks/cycle, 60s timeout)
- Support file: `references/pgbouncer-verify.sh` — verify PgBouncer handling all DB traffic

## Executor Routing

| Title Keywords | Executor |
|---------------|----------|
| PgBouncer, port 6432, gateway, infrastructure | Infrastructure (systemctl, config) |
| Vera, throughput, DealsDesk, grading, revenue, velocity, MSV | Database (psql queries) |
| Oliabo, lead production | Oliabo (oliabo_edina_leads queries) |
| Content, blog, article | Content pipeline |
| Marketplace, cleanup | Marketplace (listing counts) |
| Gamma, Neumi, threshold | Log for Brian decision |
| Default | Generic task analysis |

## Verification

After any SBOS task creation, verify completion:
```sql
SELECT status, COUNT(*) FROM successbrian_os.tasks WHERE title LIKE '%TKT-%' GROUP BY status;
SELECT issue_id, status FROM altair.issues WHERE issue_id LIKE 'TKT-%';
```

## Related

- `model-provider-rules` — enforce nemotron-3-ultra:free defaults, zero kilo-auto/free, zero ollama
- `altair.issues` — trouble ticket table (TKT-XXX format)
- `successbrian_os.tasks` — task queue (read by executor)
- `pgbouncer-enforcement` — detect and fix DB connection bypass patterns

## PgBouncer Enforcement

When discovering processes connecting directly to port 5432 instead of PgBouncer port 6432:

1. Fix the process config (DB_DSN, psql -h, or service env) to use port 6432
2. For services using `psql -h /var/run/postgresql` (Unix socket = port 5432), change to `psql -h 127.0.0.1 -p 6432`
3. For hardcoded `host=localhost port=5432`, change to `host=127.0.0.1 port=6432`
4. Add `PGPORT=6432 PGHOST=127.0.0.1` to ALL systemd service files:
   ```bash
   sudo sed -i '/^Environment=/s/$/ PGPORT=6432 PGHOST=127.0.0.1/' /etc/systemd/system/SERVICE.service
   sudo systemctl daemon-reload
   ```
5. If services resist, fix the code directly AND set PGPORT in service Environment block
6. As last resort, REVOKE CONNECT on database from PUBLIC to force PgBouncer routing

### Config Drift Remediation
Service restarts can REVERT config.yaml to forbidden models (kilo-auto/free, ollama). When violations exist, **direct file write** the correct config (do NOT use `systemctl set-environment` — it does NOT persist across service restarts for Hermes profiles):

```python
python3 -c "
content = '''model:
  default: nvidia/nemotron-3-ultra-550b-a55b:free
  free_fallbacks:
    - nvidia/nemotron-3-super-120b-a12b:free
    - openai/step-3.7-flash:free
    - bing/ling-3.0-flash-vl:free
provider:
  default: hermes
  force_fallback_on_error: true
  no_model: fallback
commands:
  require_confirmation: false
  blocked:
    - exec
    - task-stop
    - session-update
'''
with open('/home/successbrian/.hermes/profiles/PROFILE/config.yaml', 'w') as f:
    f.write(content)
"
```

### Known Direct-Connection Sources
These processes historically bypassed PgBouncer; verify they use 6432 after any service restart:
- MSV scrapers (`msv-scraper@*`) — fixed via DB_DSN in code + PGPORT env
- MSV workers (`msv-worker@*`) — fixed `psql -h /var/run/postgresql` → `psql -h 127.0.0.1 -p 6432`
- `successbrian-svc` — fixed port=5432 → port=6432
- `aggregator.py` — fixed `"host": "localhost"` → `"host": "127.0.0.1", "port": 6432`
- Hermes gateways — fixed via PGPORT env in systemd units
