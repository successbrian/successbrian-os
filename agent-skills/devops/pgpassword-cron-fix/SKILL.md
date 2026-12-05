---
name: pgpassword-cron-fix
description: Clear PG* env vars to fix psql auth from cron.
version: 1.0.0
category: devops
tags: [postgresql, cron, pgpassword, env-var, connection]
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Cron PGPASSWORD Override — Remote K11 Connection Fix

**Discovered**: 2026-09-16 during ecosystem sync monitor (SBOS Initiative 34).

**Problem**: Cron environment exports `PGPASSWORD=Mem0ry_Wr1t3!2026` (wrong for target DB). When set, `psql` uses THAT password and **ignores `~/.pgpass` entirely** — causing `password authentication failed` even though `.pgpass` has the correct credentials for the target host/user/DB.

**Root cause**: `PGPASSWORD` env var takes precedence over `~/.pgpass`. If `PGPASSWORD` is stale (set by a different profile's systemd unit, e.g. `memory_writer@127.0.0.1` password), every remote connection using `.pgpass` entries for other users/databases fails silently.

**Detection**:
```bash
echo $PGPASSWORD  # if non-empty, it will override .pgpass
env | grep -i pgpass  # shows all inherited PG* vars
```

**Fix (cron jobs)**: Clear all PG* env vars before any psql call:
```bash
env -u PGPASSWORD -u PGUSER -u PGHOST -u PGPORT psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c "SELECT 1"
```
This forces `psql` to use `~/.pgpass` exclusively, which has the correct entries:
```
100.118.53.47:5432:ecosystem_central:successbrian:Succe55Brian!2026
100.118.53.47:5432:people_unified:successbrian:Succe55Brian!2026
...
```

**Note**: For connections requiring `memory_writer` on `people_unified`, the successbrian role gets `permission denied` on certain tables (e.g., `oliabo.leads`). When this happens after clearing PGPASSWORD and connecting via `.pgpass` as successbrian, the table genuinely requires `memory_writer` — flag it, don't force the connection.
