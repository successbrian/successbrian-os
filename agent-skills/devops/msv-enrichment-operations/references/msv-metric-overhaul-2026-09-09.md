# MSV Metric & Monitoring Overhaul — 2026-09-09 (Brian-locked)

Canonical on-disk spec: `/home/agents/workspace/specs/msv-30k-metric-spec.md`.
This reference records what was wrong, what was changed, the verification evidence,
and the generalizable patterns behind each fix.

## The problem Brian called out

Real person writes (people.people.msv_date) were ~10-13K/day — 30K had NEVER been
hit on a full day — while every monitor claimed victory:
- ecosystem_central.production_daily Sep 8: msv_enrich_completed_today = 144,133
  (2,000% of a stale 10,000 target, on_track=true). Real that day: ~12.9K.
- people.tasks 'done'/'completed' flips: ~89K/day Sep 7-9 (mass markings with no
  person write — conversions/cleanups mark done without touching people.people).
- Spotcheck: relatives 0/hr — because it filtered source='msv_verified' (the
  DECOMMISSIONED scraper's tag) while current v3/firefox scrapers write
  source='msv_scraper'. Real relatives flow: ~29K/24h.
- SBOS daily_msv_metrics rows for Sep 4-8 read actual=0 (broken task-based count).

## Definition locked with Brian

1 scrape = 1 fully successful person write (msv_date stamped). Partial data on a
page is still success. NEVER hallucinate to fake success. Attempts / not-found /
blocked / task-flips-without-write never count. Goal 30K/day = 1,250/hr; floor
375/hr = behind; 62/hr = stalled. Backlog = BY DESIGN (self-work-creating); queue
size is never a health signal. Vera (DeepSeek enrichment) is unrelated to MSV.

## Consumer fixes (each now reads the one metric)

1. msv_metrics_tracker.sh (5-min cron → successbrian_os.daily_msv_metrics, goal
   30000): was counting people.tasks done/completed since 05:00 UTC; now counts
   `people.people WHERE msv_date >= CURRENT_DATE`. Deleted the fake Sep 4-8 zero
   rows. Verified: actual_count == live DB count (11,531 == 11,531).
2. production_tracker.py (both /home/agents/workspace/production_tracker.py and
   scripts/ copy): collect_msv_pipeline already used msv_date (good); the LIES came
   from (a) write_daily_rollup SUMMING hourly rows of CUMULATIVE metrics and
   (b) production_targets target_value 10,000/400. Fixes: rollup aggregation =
   `CASE WHEN bool_or(is_rate) THEN sum(metric_value) ELSE max(metric_value) END`;
   PLUS a direct-source override for msv_pipeline completed_today/24h that queries
   people.people.msv_date between day bounds (hourly rows for Sep 8 were polluted by
   a legacy collector — never trust hourly aggregation for those). Targets →
   30,000 daily / 1,250 hourly in code dict AND in ecosystem_central.
   production_targets. Deactivated msv_enrich_pending + msv_lookup_throughput.
   Verified: regenerated Sep 8 = 12,321 == direct count at same instant.
3. msv_spotcheck.py (15-min): relatives filter → source IN ('msv_scraper',
   'msv_verified'); services discovered dynamically via systemctl (was hard-coded
   8 units, fleet is 39); new "persons" metric = msv_date writes; zero-write test
   restricted to THROUGHPUT metrics so new_people (legit 0 on re-scrape) no longer
   forces DEGRADED; people.people counted via ONE indexed 3h range pass with
   conditional FILTERs + one CURRENT_DATE pass (205M-row table; never scan it 3x).
   Verified: Overall HEALTHY, persons 1,246/hr, relatives ~880/hr, 39/39 units.
4. check_msv_throughput.py (msv-throughput-check.service, hourly): was measuring
   pending-consumption deltas from pipeline_throughput and alerting "MSV Lookups
   Behind 234/h (floor 812/h)" vs a 65K/day assumption. Now measures msv_date writes
   in last hour directly; target 1,250/h, floor 375, critical 62; backlog counts are
   informational only; alerts renamed "MSV Writes ...". Verified hourly=1,224/h
   on_track=True.
5. Lyra (profile skill ecosystem-health-monitor): inserted DIRECTIVE 2026-09-09 at
   the top — backlog never flagged; heartbeats check person-write pace vs SBOS goal
   (1,250/hr), scraper OUTPUT not liveness, the :55 driver reset recovery, relative
   discovery flow; hand SBOS a fix task when flow breaks; post ideas to altair
   knowledge bridge; Vera is unrelated.
6. enrich_tracker.py (systemd msv-enrich-tracker, 30-min): wrote task-flip
   completed_today into pipeline_throughput ('msv_enrich' rows). Now uses
   get_writes_today() (msv_date); historical pre-fix values NULLed (not deleted) so
   readers see "unknown", never a lie. --daily/--status manual reports also read real
   writes per day. Stale python twin msv_metrics_tracker.py moved to
   .legacy-superseded-20260909 (the .sh is canonical).

## Feeder repair (msv_task_queue.py)

Old code: guard counted ALL pending msv_enrich (~790K) → needed < 0 → "feed skipped"
forever; the 80-99 score-and-feed path referenced msv_task_score/msv_status/phone
columns that DO NOT EXIST in people.people (would crash the instant it ran — it only
survived because the guard always skipped). New logic per 2h tick:
1. _terminalize_noise(limit=5000): mark superseded pending completed (person now has
   primary_email or a people.phones row) so workers never waste a claim. Phase 2:
   also marks junk names (invalid chars / <2 chars / junk words) → status 'failed',
   note "junk name - feeder purge".
2. _count_clean_pending: pending JOIN people lacking email+phone with valid-name
   regex (watch SQL char-class ordering: dash BEFORE space = invalid range error;
   `[A-Za-z'' -]` with dash last).
3. If clean < 2,750 → score_and_feed fresh unenriched people, MN/WI/ND/SD first then
   created_date DESC (the old 80-99 intent without the dead column).

asyncpg gotcha hit twice: conn.execute() returns a status STRING, not a cursor —
`cur.rowcount` crashes. Use `WITH upd AS (UPDATE ... RETURNING id) SELECT COUNT(*)`
via conn.fetchval().

Verified live: "Feeder: 775,538 clean pending tasks (target 2,750); top-up skipped"
+ "terminalized 5000 superseded/invalid tasks". Service restarted with new code.

## Queue composition facts (795,333 pending msv_enrich @ ~10:45 Sep 9)

- ~776K (97.6%) = real unenriched people (valid name, no email, no phone row).
- 17,769 superseded (person gained email/phone since queueing).
- 1,046 junk names; 0 orphaned.
So the pile is NOT noise — it is ~776K real people. The noise is the ~19K superseded
+junk that the feeder drains at 5K/tick (superseded AND junk, both classes). public.
msv_queue (41,720 pending, frozen 2026-06-22) is a dead legacy path — current
scrapers claim people.tasks. Junk-claim waste measured: 168 failed junk claims/day =
0.6% tax (claims ORDER BY priority DESC, id ASC). If the DB is too loaded to prove a
mutation live, run `_terminalize_noise(conn, limit=0)` — parses+plans against the
live schema with zero rows touched.

## Phase 2 (same day, after the 15/15 gate): DB saturation root cause + fix

The hourly production-tracker run was taking 25-40 min: collect_msv_people ran
`SELECT count(*) FROM people.people WHERE primary_email IS NOT NULL` — a 209M-row seq
scan (3.5+ min) EVERY HOUR. With that plus other full scans + task-generator queries,
load hit 51.5, 55 active queries, several 16-42 min old. Effects observed:
- missing production_hourly buckets (one run sat 'claimed' with no started_at —
  orphaned scheduler entry at 08:05, never executed);
- feeder cleanup ticks taking >25 min / killed on restart;
- even 20-45s indexed COUNTs timing out.

Fix: replace the full count with a pg_stats estimate (instant):
`SELECT ROUND((1-null_frac)*reltuples)::bigint FROM pg_stats, pg_class WHERE
pg_class.oid='people.people'::regclass AND pg_stats.schemaname='people' AND
pg_stats.tablename='people' AND pg_stats.attname='primary_email';`
→ ~483,036. IMPORTANT: primary_email is sparse (~0.5M of 209M — emails live in
people.emails), so a ~500K estimate is CORRECT, not a bug. Verify against where the
data actually lives before calling an estimate wrong. Patched in BOTH production_
tracker copies (code dict + running cron use scripts/ copy).

Second saturation contributor discovered the same way: a timed-out psql/python client
leaves its server-side query RUNNING (canceled client != canceled query). Every
timeout must be followed by a pg_stat_activity sweep + pg_cancel_backend, or
stragglers accumulate and pin load for tens of minutes.

## Generalizable patterns (beyond MSV)

1. Cumulative metrics in hourly tables: "completed_today"/"last 24h" rows are running
   counters. A daily rollup that SUMs them overcounts wildly (144K vs 12.9K). Rule:
   RATE metrics sum, CUMULATIVE metrics take max/last, or better — recompute the
   daily total directly from source truth.
2. Metric source-of-truth discipline: when N consumers disagree ~10x, find the
   counter that only moves on a real side effect (a row write, an insert) and fix
   every consumer to read it. Then delete/deactivate the lying counters so reaction
   engines can't govern on them.
3. Monitor source tags drift when scrapers are replaced: a monitor filtering
   source='old_scraper_tag' silently reports 0 while the new scraper writes
   source='new_tag'. When decommissioning a scraper, grep monitors for its tag.
4. Big-table counting (205M rows): one indexed range pass with FILTER columns beats
   three separate COUNT scans; partial indexes on (ts_col) WHERE source=... keep
   15-min monitors at <1s; never full COUNT(*) a 200M+ table in a periodic monitor —
   use pg_class/pg_stats estimates.
5. Liveness ≠ output: process/service checks pass while writes are 0. Any
   "N/N active" report must be paired with an output delta.
6. Re-scrape churn: a "latest write" timestamp moves rows across day buckets.
   Yesterday's total drifts down as today's re-scrapes land; verify rollups vs source
   at the same instant.
7. Slow/orphaned hourly cron runs stall siblings: an analytics cron that runs 25-40
   min blocks/queues feeder ticks and skips hour buckets. Symptom pattern: job row
   stuck 'claimed' with no started_at = orphaned scheduler entry. Keep SBOS 5-min bar
   + spotcheck as the live pacing layer; make daily rollups immune via direct
   recompute.

## Verification evidence

Phase 1 (15/15 PASS ad-hoc gate, exit 0): bash -n tracker; py_compile all 5 scripts;
spec doc present; tracker honest (11,531 == live); goal 30000; spotcheck HEALTHY w/
persons metric; throughput target=1250/h + sane rate; feeder logic (valid/junk/
multi-word names, clean>700K, terminalize path); rollup same-instant equality
(12,321 == 12,321).

Phase 2 (7/7 PASS ad-hoc gate, exit 0): py_compile all 3 changed files; both
production_tracker copies confirmed full COUNT replaced by pg_stats estimate; the
estimate query runs instantly and returns ~483K (sane); feeder live mutation
terminalized=2 (superseded + junk branches both exercised once the DB eased); name-
validation asserts pass. Earlier failed runs were TEST bugs, not code bugs: sanity
bound assumed 100M+ rows have primary_email (wrong — sparse column) and _valid_name
is shape-only (junk WORDS are caught by the SQL purge, not the Python helper).
