# Rate Limiting & Execution Pitfalls

## GitHub API
- **Sleep interval**: Use 7 seconds between requests (search/commits = 10 req/min)
- **Batch limit**: Max 30 HN usernames per foreground run (600s timeout)
- **Large batches**: Use `terminal(background=True)` for >30 users
- **Pace**: Avoid 2-second intervals (insufficient for rate limit recovery)

## HN Algolia
- **Direct API required**: Use urllib/curl directly, NOT web_search
- **400 Bad Request handling**: Drop `numericFilters`, filter client-side
- **Endpoint**: `https://hn.algolia.com/api/v1/search`

## PostgreSQL (array insertion)
- **Pitfall**: F-string escaping `{{{...}}}` does NOT produce valid array literals
- **Fix**: Use `"'{" + ",".join(tags) + "}'"`
- **Reference**: `references/sql-insert-pattern.md`

## Execution Mode
- **Cron-safe**: Write scripts to `/tmp/`, run via `terminal('python3 /tmp/script.py')`
- **NOT**: `execute_code`, python3 -c, or heredocs (blocked in cron)
- **Batch**: Use background execution for large-scale runs