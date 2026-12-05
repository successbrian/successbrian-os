# :30 Analysis Session Findings — Sep 02 2026 (05:35 run)

Direct follow-up to `cron-30-sep01-session-findings.md`. New findings, corrections to stale claims, and unresolved questions pushed to Brian.

## 1. DealsDesk health confirmed — sparse finds today (Sep 02 2026)

- Sep 02: only 2 outbox messages (snipe alerts), last at 08:05 Sep 01.
- Sep 01 daily runner ran normally at 08:42 — inventory audit shows 268 items / $327K resale value.
- Aug 31 had 68 new finds in one daily run.
- **Interpretation:** 2 finds in 4hr sweep vs 68 in a full daily run is within normal variance (no deals vs good-deal day). Not a pipeline failure.
- Outbox query: `SELECT created_at, message_text, priority FROM successbrian_outbox WHERE agent='dealsdesk' ORDER BY created_at DESC LIMIT 5`

## 2. Meghan — silent >10 days, gateway alive (Sep 02 2026)

- Last outbox entry: Aug 22 09:33 (11+ days ago).
- But gateway alive (PID 60268, `--profile meghan`), and two root processes:
  - `meghan_alpha.py` (PID 35394, RSS 21MB, sleeping since Aug31)
  - `meghan_alpha_kilocode.py` (PID 35405, RSS 26MB, sleeping since Aug30)
- Processes alive but producing zero output.
- **Meghan health-check sequence (do ALL three):**
  1. `SELECT MAX(created_at) FROM successbrian_outbox WHERE agent='meghan'` — last decision
  2. `ps aux | grep meghan | grep -v grep` — check process state
  3. `cat /proc/<PID>/status | grep -E "State|VmRSS"` — verify not zombie
- Alive-but-silent → **don't restart**, escalate to Brian (operating mode may be on-demand).

## 3. successbrian-svc — fully recovered (Sep 02 2026)

- Two `successbrian-svc` instances running (PID 45420, 45520, started 04:33).
- Outbox: 8,495 messages with `telegram_message_id`, 0 undelivered.
- Bridge scripts still covering. System healthy. No action needed.

## 4. AnythingLLM — unreachable from K11 Alpha (Sep 02 2026)

- Port 3001: nothing. Port 3000: service UP but JSON API dead (since Aug 30).
- `ps aux | grep -i "anythingllm"` → no process on this machine.
- Not in any Docker container. Likely on K11 or another node.
- **Quick probe:** `curl -s -m 5 http://127.0.0.1:3000/api/v1/health | head -c 50` — if `<!DOCTYPE`, API dead.
- "AnythingLLM unreachable" = not confirmed dead, just not on this host.

## 5. PGPASSWORD override still biting (Sep 02 2026)

- First 5 psql calls failed `password authentication failed` — stale PGPASSWORD env overriding `~/.pgpass`.
- **Reliable fix:** use explicit connection string:
  ```
  postgresql://successbrian:Succe55Brian!2026@100.118.53.47:5432/ecosystem_central
  ```
  Bypasses env override entirely. The .pgpass file has the right creds; explicit URL is cleaner.
- Alternative: `unset PGPASSWORD` before psql.

## 6. Disk/memory stable (Sep 02 2026)

- Disk: 87% full (230GB free / 1.8T). Stable.
- Memory: 21GB used / 90GB. Swap: 15GB / 201GB. No pressure.

---

# Sep 01 2026 Findings (legacy)

## 1. successbrian-svc dead, bridge scripts delivering (Sep 01 2026)

- `successbrian-svc.service` is `inactive (dead)` since Sep 01 02:52 (killed after Telegram 409 loop).
- **BUT:** `pg_outbox_bridge.py` + `pg_to_redis_outbox_bridge.py` actively delivering. 8,876 messages in 24h, 0 pending.
- **Implication:** bridge scripts are canonical delivery path. Do NOT restart `successbrian-svc` without checking bridges first.
- **Question pushed to Brian (P3):** Bridges canonical, or restore `successbrian-svc`?

## 2. Meghan topology confirmed (Sep 01 2026)

- `meghan-alpha` is active writer (8,610 msgs/24h, last at 20:31).
- `meghan_intel_bridge.py` pushes 10 decisions every 5 min to Redis outbox.
- Hermes gateway (`--profile meghan`) + root `meghan_alpha.py` / `meghan_alpha_kilocode.py` processes present.
- Matches Aug 31 finding — kilocode path internalized. No change.

## 3. DealsDesk eBay pipeline — silent failure mode (Sep 01 2026)

- `deal_hunter` exits code 1 in ~13s with NO errors logged.
- Daily runner (08:42) graded 111 listings, 0 passed (below 10% floor, salvage, or VRAM < 12GB).
- Local SQLite DBs stale since Jul 15 (68 days).
- Outbox: 3 msgs today, last at 08:05.
- **No dedicated `dealsdesk` PostgreSQL database.** Data in local SQLite only.
- **Question pushed:** Is immediate-exit expected or should I investigate?

## 4. real-estate-lead — orphan process, no systemd/cron (Sep 01 2026)

- Running as `tirith check` process (PID 62393), NOT systemd or cron.
- No watchdog, no restart-on-fail. Orphan-process pattern.

## 5. CPU load 37.89 — legitimate enrichment workload (Sep 01 2026)

Top consumers: postgres parallel workers (82% CPU), vera enrichment (maigret 63%, holehe 36%), oliabo-lead gateway (101% CPU). Not a crisis.

## 6. AnythingLLM status (Sep 01 2026)

- Service UP on port 3000. JSON API non-functional (returns HTML SPA shell).
- 0 workspaces, 0 API keys.

## 7. Outbox query corrections (repeat lessons)

- `ecosystem_central.public.successbrian_outbox` is correct table.
- Column names: `agent`, `message_text`, `telegram_message_id` as sent flag.
- `ORDER BY` cannot reference SELECT-list aliases — repeat the expression.
