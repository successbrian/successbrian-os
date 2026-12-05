# Sep 11 2026 — Discovery rows are not enriched social profiles

## Observation

The 02:25 CDT night audit (`llm_trainer.altair.agent_dreams` ID 2608) reported “zero profiles across every platform in the last 24h.” A broader live check at 09:50 CDT found **3,815 `people.social_profiles` rows across 2,307 distinct people and 11 platform strings** in the last 24 hours.

The apparent contradiction is semantic, not a pipeline win:

- 0 of those 3,815 rows had `profile_url`
- 0 had `handle` or `username`
- 0 had `bio`
- 0 had `last_scraped`
- 0 had `headline`, `current_company`, or `location`

The rows were Holehe-style site-discovery markers (including `office365.com`, `spotify.com`, `twitter.com`, and other domains), not enriched social profiles with usable identity/context. The night audit’s “zero enriched profiles” conclusion was directionally right; its absolute “zero profiles” wording was too broad.

## Reusable health query

```sql
SELECT
  count(*) AS discovery_rows_24h,
  count(DISTINCT person_id) AS people_24h,
  count(*) FILTER (WHERE profile_url IS NOT NULL AND trim(profile_url) <> '') AS with_url,
  count(*) FILTER (WHERE handle IS NOT NULL AND trim(handle) <> '') AS with_handle,
  count(*) FILTER (WHERE bio IS NOT NULL AND trim(bio) <> '') AS with_bio,
  count(*) FILTER (WHERE last_scraped IS NOT NULL) AS with_scrape_time
FROM people.social_profiles
WHERE created_at >= now() - interval '24 hours';
```

Query raw platform strings and normalized aliases before declaring a platform dead. Report **distinct people**, **rows**, **completeness**, and **freshness** separately.

## Holehe operating signal

At the same snapshot:

- `holehe_enrich`: 55,515 blocked, 377,982 pending, 240,150 completed, 75,276 done
- 525 tasks completed in the prior 24h; only 138 had a non-empty `platforms_found` result
- `/home/successbrian/logs/holehe_turbo_cron.log` repeatedly showed batches with most tasks requeued for rate limiting, including `0 tasks, 0 platforms found, 15 rate-limited requeued`

A high requeue ratio is a throughput blocker even while the worker process is alive. Add a rate-limit circuit breaker and report blocked/requeued tasks separately from completed tasks.

## Control-plane rule

`systemctl` reported `vera_enricher`, `holehe-turbo`, and `holehe-task-generator` inactive, while `pgrep` found live processes for Vera, the Holehe generator, Holehe Turbo, and the enrichment worker. Treat this as an **orphan/control-plane mismatch**, not as proof that the worker is stopped and not as a reason to blindly restart it.

Health checks must combine:

1. systemd unit state;
2. `pgrep`/PID ownership;
3. recent DB output deltas;
4. queue age and blocked/requeue counts.

## Operating changes

- Never equate a site-discovery row with a usable social profile.
- Require URL/handle/username or bio/context plus scrape freshness before calling social enrichment successful.
- Normalize platform names, but preserve the raw value for auditability.
- Treat backlog **age plus zero output delta** as the failure signal; backlog count alone is not sufficient.
- Keep finder, validator, sender, and social-enrichment SLOs separate.
- Prefer one instrumented cohort with a response/booking/revenue receipt over another large unowned queue.
