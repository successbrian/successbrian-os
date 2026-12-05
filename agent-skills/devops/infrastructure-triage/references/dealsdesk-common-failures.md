# DealsDesk Common Failure Patterns (Aug 2026)

## Gateway Down for Days/Weeks

**Symptom:** `dealsdesk` command not found or Hermes profile unreachable. Gateway shows "not running."

**Root cause:** The DealsDesk Hermes gateway was running as a bare `hermes gateway restart` from a bash shell, not under systemd. When it died (SIGTERM, loadavg 23+), nothing restarted it. Gateway was down for 16 days (Jul 20 – Aug 5, 2026) without detection.

**Fix:**
```bash
hermes gateway install --profile dealsdesk
systemctl --user enable --now hermes-gateway-dealsdesk
```

**Verification:** `systemctl --user is-active hermes-gateway-dealsdesk` → active

**Pitfall:** The `dealsdesk` Hermes profile ≠ `dealsdesk-agent.service` (Python deal scanner). They are separate things. The Hermes gateway is what Brian chats with. The Python service scrapes deals. Both need to be running.

## DB Error: `column excluded.price does not exist`

**Symptom:** Journal shows `[pipeline] Failed to route deal to deal_pipeline: column excluded.price does not exist`

**Root cause:** `dealsdesk_agent.py` had an ON CONFLICT clause referencing `EXCLUDED.price` but the `deal_pipeline` table uses `acquisition_cost`, not `price`. The fix was committed Aug 4 but the running process (PID from Jul 29) had old code loaded.

**Fix:** Restart the systemd service to pick up the fixed code:
```bash
sudo systemctl restart dealsdesk-agent.service
```

**Lesson:** When source code is fixed in git, check if the running process predates the fix. Use `ps -o lstart` to see process start time.

## DB Error: `not all arguments converted during string formatting`

**Symptom:** `Postgres error: not all arguments converted during string formatting` in dealsdesk-agent logs.

**Root cause:** The `marketplace_listings` INSERT had 12 params but only 11 `%s` placeholders. An orphan `f"p{priority}"` param had no matching column.

**Fix:** Remove the orphan param from the params tuple. Count placeholders vs params carefully — multi-line tuples make this easy to miscount.

## DB Error: `no unique or exclusion constraint matching the ON CONFLICT specification`

**Symptom:** After fixing param count, ON CONFLICT on `marketplace_listings` fails.

**Root cause:** The unique index `idx_marketplace_listings_source_url` is PARTIAL — `WHERE ((url IS NOT NULL) AND (url <> ''::text))`. PostgreSQL requires the ON CONFLICT clause to include the index predicate for partial indexes.

**Fix:** Change from:
```sql
ON CONFLICT (source, url) DO UPDATE SET ...
```
To:
```sql
ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET ...
```

**Verification:** Test the upsert against live DB with dummy data, verify no error, clean up.

## Duplicate Services Running Same Script

**Symptom:** Two `dealsdesk_agent.py` processes running simultaneously, both with PPID 1.

**Root cause:** TWO systemd services run the same script:
- `dealsdesk-agent.service` — runs 24/7, continuous scan loop
- `dealsdesk-pipeline.service` — triggered by `dealsdesk-pipeline.timer` every 2 hours, also runs the same continuous loop

Both run `/usr/bin/python3 /home/dealsdesk/dealsdesk_agent.py` with infinite loops, causing duplicate work.

**Detection:** Check cgroups — `cat /proc/<PID>/cgroup` reveals which service spawned each process.

**Fix:** TBD — consolidate into one service or give them different entry points.
