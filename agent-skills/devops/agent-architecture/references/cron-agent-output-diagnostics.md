# Cron Agent Output Diagnostics — Is It Actually Working?

A running gateway and firing cron jobs don't mean the agent is producing useful output. This reference covers the diagnostic pattern for catching agents that are alive but producing garbage.

## The Failure Mode: Self-Feed Drift

A cron agent that can't execute its planned search strategies (due to tool restrictions, skill loading failures, or broken SearXNG) may silently fall back to consuming RSS feeds or scraping random URLs. This produces rows in the DB — so lead counts go up — but the data is worthless for prospecting.

**Signature:** Source column shows `self-feed:https://...` instead of `dead_mlm_sipology_linkedin`, `general_scout_*`, or other strategy-named sources.

**What happened (June 10-11, 2026):** The dead-mlm agent's "search" cycle stopped running SearXNG strategies (LinkedIn, Reddit, YouTube) and started scraping obituaries, People magazine articles, Wikipedia pages, and Instagram profiles. 131 rows inserted in ~30 minutes — zero of them relevant. The only real Sipology leads (67) were from the original SignalHire batch on June 9.

## Diagnostic Query Sequence

Run these in order. Each narrows the problem.

### 1. Count Check

```python
import subprocess
pgpass = "Mem0ry_Wr1t3!2026"
env = {"PGPASSWORD": pgpass, "PATH": "/usr/bin:/bin"}

r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
     "-c", "SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE city = '<agent-city>';"],
    capture_output=True, text=True, env=env
)
print(r.stdout if r.returncode == 0 else f"ERROR: {r.stderr[:200]}")
```

### 2. Source Breakdown — The Key Diagnostic

```python
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
     "-c", "SELECT source, COUNT(*) AS leads, MIN(discovered_at)::timestamp AS first_found, MAX(discovered_at)::timestamp AS last_found FROM lead_scraper.oliabo_leads WHERE city = '<city>' GROUP BY source ORDER BY leads DESC;"],
    capture_output=True, text=True, env=env
)
print(r.stdout)
```

**What to look for:**
- `self-feed:` prefixes → agent is consuming random web content, not executing strategies
- Multiple distinct strategy names → agent IS rotating (good sign even if counts are low)
- All leads from a single timestamp burst → agent did one batch then stopped searching
- `last_found` more than 24h old → agent has stopped producing

### 3. Schema Discovery

Never assume column names. Always verify first:

```python
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
     "-c", "\\d lead_scraper.oliabo_leads"],
    capture_output=True, text=True, env=env
)
print(r.stdout)
```

**Common mismatch traps:**
- `created_at` does NOT exist — use `discovered_at`
- `email` column does NOT exist on `oliabo_leads` — use `phone` / `whatsapp` for contact info
- `notes` is available for search strategy tags

### 4. Recent Entries — Content Quality Check

```python
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
     "-c", "SELECT discovered_at::timestamp, source, LEFT(notes, 80) AS notes_preview FROM lead_scraper.oliabo_leads WHERE city = '<city>' ORDER BY discovered_at DESC LIMIT 5;"],
    capture_output=True, text=True, env=env
)
print(r.stdout)
```

If the sources are random URLs from unrelated domains, the agent has derailed.

### 5. Contact Info Health

```python
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
     "-c", "SELECT status, COUNT(*) FROM lead_scraper.oliabo_leads WHERE city = '<city>' GROUP BY status ORDER BY status;"],
    capture_output=True, text=True, env=env
)
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central",
     "-c", "SELECT SUM(CASE WHEN phone IS NOT NULL AND phone != '' THEN 1 ELSE 0 END) AS has_phone, COUNT(*) AS total FROM lead_scraper.oliabo_leads WHERE city = '<city>';"],
    capture_output=True, text=True, env=env
)
```

## The Root Cause: Why Cron Agents Drift

Common reasons a cron agent stops executing its prompt strategies and falls into self-feed mode:

| Cause | Symptom | Fix |
|-------|---------|-----|
| SearXNG unreachable | 0 results from `web_search`, agent falls back to RSS | Restart SearXNG container, verify at http://100.118.196.66:8888 |
| `cron_mode: deny` blocks terminal | Agent can't run `curl`, holehe, maigret | Set `cron_mode: allow` in config.yaml (safe for cron-only gateways) |
| Required skill missing | Agent gets no tool guidance, defaults to generic scraping | Check `cron/jobs.json` skills list, verify they exist in profile's `skills/` dir |
| Prompt too long / truncated | Agent loses the strategy rotation instructions | Check cron job output for truncation; keep prompts under 4K chars for critical instructions |
| A2A hub unreachable | Agent can't send reports, works blind | Check hub at http://100.118.196.66:18087 with `rpc.discover` |
| Cron job `deliver: local` | Reports go to the agent's own session DB, never to altair | Change to `deliver: origin` or add a second delivery target |
| Profile model mismatch | Agent can't access its configured model | Verify config.yaml model/provider are valid and API keys work |

## Running PSQL Queries with Special Characters in Passwords

The `memory_writer` password `Mem0ry_Wr1t3!2026` contains `!`, which triggers bash history expansion in double quotes and multi-line heredocs.

**DO — use Python subprocess with env dict:** (works every time)
```python
import subprocess
r = subprocess.run(
    ["psql", "-h", "127.0.0.1", "-U", "memory_writer", "-d", "ecosystem_central", "-c", "SQL"],
    capture_output=True, text=True, env={"PGPASSWORD": "Mem0ry_Wr1t3!2026", "PATH": "/usr/bin:/bin"}
)
```

**DO — use single quotes for inline PGPASSWORD in terminal:** (works for simple queries)
```bash
PGPASSWORD='Mem0ry_Wr1t3!2026' psql -h 127.0.0.1 -U memory_writer -d ecosystem_central -c "SQL"
```

**DON'T — use export:** The `!` is expanded even inside export.
**DON'T — use `.pgpass`:** Not reliably read by psql subprocesses in cron mode.
**DON'T — use multi-line heredocs in terminal tool:** The `!` gets interpreted by bash in certain quoting contexts.

When in doubt about which approach works, use `execute_code` with Python subprocess — it gives you proper error messages (actual SQL errors instead of cryptic "password authentication failed"), handles special characters correctly, and doesn't mask the password in output.
