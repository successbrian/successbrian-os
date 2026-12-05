# SearXNG Engine Health + Orphan Refiller Confirmation

Session findings from the Fri 2:50am shift, Aug 21, 2026. Two reusable diagnostics that
took ~15 min to rediscover and should be one-look next time.

## 1. SearXNG engine health (the search backbone)

The enrichment workers (`people-enricher`, `thatsthem`, `maigret`, `searxng-worker`) all
depend on SearXNG. When they report "no contact found" or zero throughput, check SearXNG
engine health FIRST — a stalled pipeline is often a dead search engine, not a dead worker.

**The instance is the docker container `searxng-alpha` on `localhost:8891`** — NOT the
native service. The `searxng-native.service` unit is **MASKED** (intentionally replaced by
the docker container). Lyra flags it as "service_down (inactive)" every cycle — a false
alarm. Verify with `systemctl list-unit-files | grep searxng-native` before treating it as
an outage.

Test individual engines explicitly. The default multi-engine query hides WHICH engine is
failing:

```bash
curl -s 'http://localhost:8891/search?q=test&format=json&engines=bing'       # works → returns results
curl -s 'http://localhost:8891/search?q=test&format=json&engines=google'     # "Suspended: CAPTCHA"
curl -s 'http://localhost:8891/search?q=test&format=json&engines=duckduckgo' # rate-limited
```

Engine states observed (Aug 2026):
- **Bing** — the reliable one. Returns results. Point workers here.
- **Google** — CAPTCHA-suspended. Response body shows
  `unresponsive_engines: [["google", "Suspended: CAPTCHA"]]`.
- **DuckDuckGo** — rate-limited. Container logs show
  `SearxEngineTooManyRequestsException (suspended_time=180)` plus
  `httpx.ConnectTimeout` to `html.duckduckgo.com`.

`docker restart searxng-alpha` clears the suspended-engine state (Bing keeps working), but
external rate limits (DuckDuckGo) re-suspend on the next burst — a restart is a band-aid,
not a fix. The durable fix is to make workers query the known-good engine explicitly.

The container config (`/etc/searxng/settings.yml` inside the container) uses
`use_default_settings.engines.keep_only: [bing, duckduckgo, google, brave, startpage]` —
so the "which engine is actually usable" answer changes over time as each upstream
rate-limits or CAPTCHA-blocks. Re-test engines periodically rather than assuming Bing
stays good forever.

### False-alarm de-noising (MASKED vs PHANTOM vs DOWN)

- **MASKED** (`searxng-native.service`): `inactive` by design — replaced by docker.
  Lyra reads it as "down". Not an outage.
- **PHANTOM** (`holehe-social-finder`): no such unit exists at all — not-registered,
  not down. Lyra flags "service_down (inactive)" anyway.
- **DOWN**: an actual registered unit that stopped. Only this one warrants action.

Distinguish the three before chasing a "service_down" alert.

## 2. Orphan refiller confirmation (time-based, before you stop it)

The `enrich` task queue showed 1.84M pending — but "high pending" alone is not proof of an
orphan. The killer evidence was `MAX(completed_at)` = 15 days ago (Aug 6) while the refill
timer kept pumping ~4K tasks/2h into it. Zero completions in 24h + stale last-completion =
orphaned, regardless of pending count.

```sql
-- Is this queue truly orphaned? 0 rows in 24h + stale MAX(completed_at) = yes.
SELECT COUNT(*) AS completed_24h,
       MAX(completed_at) AS last_completion
FROM people.tasks
WHERE task_type = 'enrich' AND status != 'pending';
```

Then find and stop the refill timer (REVERSIBLE — record the exact unit name in your report
so it can be re-enabled if a worker is ever pointed at the queue):

```bash
systemctl list-timers --all | grep -iE 'refill|feed|queue'          # find the .timer
systemctl cat refill-enrichment-queue.service | grep ExecStart       # confirm it writes people.tasks
sudo systemctl stop refill-enrichment-queue.timer refill-enrichment-queue.service
sudo systemctl disable refill-enrichment-queue.timer
```

The refiller unit was `refill-enrichment-queue.timer` →
`refill-enrichment-queue.service` → `refill_enrichment_queue.py` (description: "Fills
people.tasks so Vera+Gamma workers don't scan big tables"). Those Vera+Gamma workers were
narrowed to `holehe_*` only, so the `enrich` feed had no consumer.
