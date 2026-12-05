# Task Reporting Canon

## Adding a New Script

1. Ensure `task_reporter.py` is accessible (importable from the script's working directory or PYTHONPATH)
2. Add `from task_reporter import report` at the top
3. Initialize counters before the work loop:
   ```python
   items_found = 0
   items_processed = 0
   errors = 0
   cycle_start = time.time()
   ```
4. Increment inside the loop
5. Call at the end of each cycle:
   ```python
   report(agent_name="my_script", task_type="my_work",
          status="complete",
          items_found=items_found,
          items_processed=items_processed,
          errors=errors,
          duration_seconds=time.time() - cycle_start,
          result={"detail_key": "any extra JSONB data"})
   ```

## Status Values

- `complete` — All work succeeded
- `partial` — Some succeeded, some failed (include error count)
- `failed` — Script crashed or all work failed
- `timeout` — Hit time limit before finishing

## On Remote Machines (no psql)

Some machines (like Foxtrot4) don't have `psql` installed. The psycopg2-based reporter handles this:

1. Copy `task_reporter.py` via scp
2. The file MUST use psycopg2 instead of subprocess psql — check if `which psql` returns nothing
3. Connection string: Tailscale IP `100.118.53.47:5432` as `successbrian` (trust auth)
4. **Prerequisite:** PostgreSQL on K11 must be configured to accept the remote connection:
   - `listen_addresses = 'localhost,100.118.53.47'` in postgresql.conf
   - `host people_unified successbrian <remote-tailscale-ip>/32 trust` in pg_hba.conf
   - `sudo systemctl restart postgresql` after config change
5. Test: `python3 -c "from task_reporter import report; report('test','verify',items_found=1)"`
6. Verify on K11: `psql -c "SELECT source, event FROM public.scrape_logs WHERE source='<hostname>' ORDER BY id DESC LIMIT 3"`

## Vera Payload Format (Canonical)

Vera posts to `scrape_logs` directly (not via task_reporter). Its event name is `vera_enricher_run` and its payload has this top-level structure:

```json
{
  "agent": "Vera_Enricher",
  "node": "k11-alpha",
  "completed": 5,
  "errored": 0,
  "results": [
    {
      "task_id": 860085,
      "person_id": 61977,
      "duration_seconds": 8.567,
      "emails_found": [],
      "score_before": 39,
      "score_after": 39,
      "urls_found": ["https://..."],
      "socials_found": [],
      "holehe": {"valid": 0, "invalid": 0}
    }
  ]
}
```

Lyra extracts `completed` and `errored` for aggregation. The per-person `results` array is for deep-dive debugging.

## Lyra Anomaly Detection

Lyra (`/home/successbrian/.hermes/profiles/altair/scripts/lyra_daily.py`) runs from cron and:

1. **Builds activity report** from `public.scrape_logs` — groups by agent/task, sums found/processed/errors
2. **Compares today vs yesterday** — run counts, found counts, error levels
3. **Flags silent agents** — had data yesterday, zero today (highest priority)
4. **Sends structured data to DeepSeek API for AI analysis**

### AI Analysis Pattern (DeepSeek API call)

The `analyze_with_ai()` function sends the raw activity JSON to DeepSeek via direct API call (not through Hermes CLI — `hermes prompt --no-tools` was too slow because it loads the full system prompt):

`hermes prompt` alternative tested & rejected: loads AGENTS.md, SOUL.md, memory, skills list, tool descriptions — ~20K tokens of overhead just to call one analysis endpoint. Direct API call sends only the prompt (~1K tokens). Use direct HTTP API for one-shot LLM calls from scripts.

```python
def analyze_with_ai(activity):
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    # fallback to .env file if not in env
    
    payload = json.dumps({
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 500,
        "temperature": 0.3
    })
    req = urllib.request.Request(
        "https://api.deepseek.com/v1/chat/completions",
        data=payload.encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
    )
    resp = urllib.request.urlopen(req, timeout=60)
    data = json.loads(resp.read())
    return data["choices"][0]["message"]["content"]
```

The prompt asks Lyra to provide:
- **Summary** — one sentence overview
- **Anomalies** — distinguish real problems from expected behavior (e.g., holehe having 50 runs with 0 results = resource drain, not a crash)
- **Optimization suggestions** — patterns worth improving
- **Health score** — 1-10 rating

The AI analysis is posted back as its own `lyra:daily_analysis` task report, so historical analysis is tracked.

**Key insight:** Hardcoded threshold comparisons miss context. The AI knows that 50 holehe runs with 0 results is a resource drain while 192 Vera runs with 0 errors is efficient. It also catches things simple rules wouldn't, like "16 hours of compute with zero return."

## Using the LLM Training DB for Lyra Analysis

When Lyra identifies an anomaly, she can also query `llm_trainer` for historical patterns:
```sql
SELECT category, difficulty, COUNT(*) FROM altair.gemma4_training
WHERE tags && ARRAY['troubleshooting', 'infrastructure']
GROUP BY category, difficulty;
```
This connects the ops monitoring directly back to the training data — any anomaly worth investigating should also become a training example.

## Verification Commands

```sql
-- Recent reports
SELECT source, event, (payload->>'items_found')::int as found,
       (payload->>'duration_seconds')::float as dur_sec,
       timestamp::time
FROM public.scrape_logs
WHERE timestamp >= CURRENT_DATE
ORDER BY id DESC LIMIT 20;

-- Today's summary
SELECT SPLIT_PART(event, ':', 1) as agent,
       COUNT(*) as runs,
       SUM((payload->>'items_found')::int) as total_found,
       SUM((payload->>'errored')::int) as total_errors
FROM public.scrape_logs
WHERE timestamp >= CURRENT_DATE
GROUP BY 1 ORDER BY 2 DESC;

-- Check writeable
SELECT source, event FROM public.scrape_logs
WHERE source = '<machine-name>' ORDER BY id DESC LIMIT 3;
```
