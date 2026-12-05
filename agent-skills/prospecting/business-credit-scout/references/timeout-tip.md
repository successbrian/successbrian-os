# Timeout Tip for Business Credit Scout Scripts

When running scout_credit_showhn_github_v2.py or similar scripts in the foreground, you may encounter timeout errors (exit code 124) due to GitHub API rate limiting and network latency. The script includes 7-second sleeps between requests to stay within the unauthenticated limit of 10 requests/minute.

**Recommendations:**

1. **Increase foreground timeout**: When invoking the script manually, use a higher timeout (e.g., 300 seconds) or run it with `background=true` and `notify_on_complete=true` via the Hermes terminal tool.

2. **Prefer cron execution**: The cron job for business-credit-scout (ID: 6c9917173c2e) runs with a sufficient timeout and successfully processes the script. Ensure the cron schedule (`12 */2 * * *`) remains active.

3. **Monitor rate limits**: If you see frequent 403 responses from GitHub, increase the sleep interval to 10-15 seconds temporarily.

4. **Check output directory**: Successful runs produce markdown logs under `/home/successbrian/.hermes/profiles/altair/cron/output/6c9917173c2e/` with timestamps matching the run time.

See also references/sep9-2026-showhn-github-run.md for the latest successful run details.