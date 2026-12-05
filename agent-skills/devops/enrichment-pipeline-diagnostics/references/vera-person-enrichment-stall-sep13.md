# Vera Person Enrichment Stall — Sep 13 2026 Diagnostic Pattern

**Symptom:** `vera_enricher` process running but 0 throughput; 0 pending `vera_enrich` tasks.

**Misdiagnosis trap:** Restarting Vera when its queue is empty fixes nothing — Vera is a
LAST-SHOT enricher (per `references/vera-enrichment-architecture.md`): it only receives tasks
after MSV + maigret/social have failed on a person. An empty Vera queue means upstream feeders
aren't producing, NOT that Vera is broken.

## Diagnostic sequence

1. **Check failed sibling services FIRST** (per `references/maigret-vera-queue-starvation-sep5-2026.md`):
   ```
   systemctl list-units --type=service --state=failed
   ```
   The `maigret-enricher.service` is the critical upstream gate: Vera only gets tasks after
   maigret completes on a person. If maigret is FAILED, Vera's queue stays at 0.

2. **Verify Vera queue is genuinely empty:**
   ```sql
   SELECT count(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';
   -- 0 = queue empty, NOT a Vera failure
   ```

3. **Check upstream completion rate:**
   ```sql
   SELECT status, count(*) FROM people.tasks WHERE task_type = 'maigret_enrich' GROUP BY status;
   -- If `in_progress` is 0 and no recent completions → maigret stalled
   ```

4. **Check MSV upstream** (the original gate):
   ```sql
   -- People MSV completed but not yet cycled through maigret/Vera:
   SELECT count(*) FROM people.people WHERE msv_date IS NOT NULL AND vera_result IS NULL;
   ```

## Common Sep 2026 causes

- **maigret-enricher.service FAILED** (Sep 5 pattern) — restarted it, queue immediately gained tasks.
- **MSV scrapers at 0% success** — 8 `verified_msv_scraper` processes running but producing nothing.
  Nothing completes → no maigret candidates → no Vera tasks. Fix MSV first.
- **DeepSeek DEPROVISIONED** (Sep 4–13) — validation step in the funnel is dead. Tasks that depend
  on DeepSeek for result validation get blocked and never reach terminal `completed`. This can
  starve Vera's input pipeline even when MSV+maigret appear healthy.

## Sep 13 snapshot

- `vera_enricher` running (PID 22381, systemd, Restart=always) — sleeping 300s between cycles
- SearXNG up (`100.118.196.66:8888` returns 200)
- 0 pending `vera_enrich` tasks (confirmed terminal: 95,722 cancelled, 591,402 completed, 13,992 not_found)
- `vera_task_generator.py` log: "No candidates — vera_enrich generator has no new candidates" (72h)
- 13,992 `not_found` tasks = terminal results, NOT pending work — do NOT re-queue unless
  explicitly desired by a fresh method
- 1,155 Oliabo leads still missing emails (downstream impact)

## Fix pattern for Sep 13

1. Fix MSV upstream (Cloudflare blocks, DOM staleness, rate limits — see `references/msv-scraper-optimization/references/` for Cloudflare avoidance patterns)
2. Restart `maigret-enricher.service` if failed
3. If DeepSeek is needed for validation, ensure balance > $0 (DEPROVISIONED in Sep 2026)
4. Vera will refill automatically once upstream produces candidates

Do NOT restart `vera_enricher` when its queue is empty and services report healthy — the
empty queue is correct behavior, not a failure.
