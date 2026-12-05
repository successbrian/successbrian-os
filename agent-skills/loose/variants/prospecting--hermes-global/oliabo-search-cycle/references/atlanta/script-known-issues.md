# Known Script Issues — `~/hermes_scripts/`

Documented bugs found during live cycle execution that haven't been fixed in the `.py` files yet. Fix these when you next touch the scripts.

---

## 1. `atlanta_a2a_cycle.py` — Events query uses nonexistent `description` column

**Line 213-214 (the SQL query):**
```python
cur2.execute("""
    SELECT id, event_name, event_date, venue, city, state, speaker, description
    FROM people.events
```
Note that `description` does not exist in `people.events` (per `atlanta-schema-notes.md`). Safe columns are: `id`, `event_name`, `pipeline`, `event_date`, `start_time`, `venue`, `city`, `state`, `speaker`, `is_active`.

**Fix:** Remove `description` from the SELECT list (line 214). The query currently fails silently — the exception handler catches the error, prints `Event query error: column "description" does not exist`, and returns an empty events list with no follow-up. This means no upcoming events are ever reported even when they exist in the DB.

**Also fixed the `LIKE` pattern** — The WHERE clause uses `LOWER(city) = 'atlanta'` which misses mixed-case entries. Per schema notes, city is mixed-case; use `ILIKE` or `LOWER()` consistently.

**The fixed query should be:**
```sql
SELECT id, event_name, event_date, venue, city, state, speaker
FROM people.events
WHERE is_active = TRUE
  AND (LOWER(venue) LIKE '%atlanta%' OR LOWER(city) = 'atlanta' OR state = 'GA')
  AND event_date >= CURRENT_DATE
ORDER BY event_date
LIMIT 10
```

---

## 2. `atlanta_event_search.py` — Import ordering

**Line 7 vs Line 15:** The `search()` function at line 7 uses `urllib.parse.quote()` but `import urllib.parse` doesn't appear until line 15 (after the function definition, before the query list). Python hoists module-level imports before any function runs, so it works — but it's fragile. Moving a function call before the import or refactoring will break.

**Fix:** Move `import urllib.parse` to the top of the file, before the `search()` function definition, alongside `import urllib.request, json`.

**Additional issue:** The endpoint URL is hardcoded as `http://100.118.196.66:8888/search` — this should be configurable (env var or passed argument) for portability.

```python
#!/usr/bin/env python3
"""Search for Oliabo events and health/wellness events in Atlanta area."""
import urllib.request, urllib.parse, json

SEARXNG = os.environ.get('SEARXNG_URL', "http://100.118.196.66:8888/search")

def search(q):
    url = f"{SEARXNG}?q={urllib.parse.quote(q)}&format=json&language=en-US&pageno=1"
    ...
```

---

## 3. SearXNG locality blindness

SearXNG at `100.118.196.66:8888` frequently returns **non-Georgia results** for Atlanta-specific queries — see results from Pittsburgh, San Antonio, Reynosa (Mexico), and generic dictionary pages for queries like `"health wellness networking Atlanta July 2026"` or `"fitness expo Atlanta 2026"`.

This is a recurring pattern (not a transient blip). Workarounds:
- Use the `site:*.edu` or `site:*.org` operator to filter to event-hosting domains
- Use `site:eventbrite.com` or `site:meetup.com` specifically
- Fall back to browser-based search (`browser_navigate` + `web_extract`) for critical event discovery cycles
- Consider adding a hard Atlanta filter: append `&safesearch=0&categories=news` or use the SearXNG category parameter `&category=news` if supported

---

## 4. Concurrent cron jobs race on `write_file` to the same path

**Observed 2026-07-08:** When a cron job calls `write_file` to create `atlanta_a2a_cycle.py`, and a sibling cron job (other profile) runs simultaneously and also writes the same file, Hermes warns:

```
was modified by sibling subagent '...' but this agent never read it.
Read the file before writing to avoid overwriting the sibling's changes.
```

**Consequence:** The file content may be an interleaved or lost update. The agent's own changes could be silently overwritten if the sibling subagent finishes second.

**Mitigations:**
- Use unique file paths per agent: `atlanta_a2a_cycle.py` is the shared path but each agent should use unique filenames or place scripts in the profile directory (`~/.hermes/profiles/<profile>/scripts/`).
- Before writing, read the file to detect stale content from a prior partial write.
- Simpler fix: Name your script files with the agent ID embedded (e.g. `atlanta_oliabo_atlanta_a2a_cycle.py` rather than `atlanta_a2a_cycle.py`) so only one cron job writes there.

**Current state:** The canonical cycle script lives at `/home/successbrian/hermes_scripts/atlanta_a2a_cycle.py` with `AGENT = 'oliabo-atlanta'` hardcoded. Other agents using the same path would collide. If adding a second agent, give it a separate file.

---

## 5. Pipeline state file — sibling-subeagent race condition on `write_file`

**Observed 2026-07-11:** When `oliabo-atlanta` writes to `~/.pipeline_state.json` during a cycle, if another profile's cron job (e.g. `oliabo-chicago`) is also writing to the same file at the same time, Hermes warns:

```
was modified by sibling subagent '<uuid>' but this agent never read it.
Read the file before writing to avoid overwriting the sibling's changes.
```

This is the **same state file** (same path for all profiles — there's no per-profile pipeline state) so ALL city scouts racing to update it can collide.

**Mitigations:**
- **Read before write** — Before writing new pipeline state, read the current file first to check for sibling changes. Merge the sibling's data with yours rather than blindly overwriting.
- **Per-agent state keys** — Consider splitting the file into per-agent keys so scouts don't step on each other:
  ```json
  {
    "oliabo_atlanta": {"total": 407876, "consecutive_zero": 0, ...},
    "oliabo_chicago": {"total": 12345, ...}
  }
  ```
- **Lower severity:** The collision risk is low (~0.5s write window) and the consequence is one cycle's state being lost and re-initialized next cycle. Not a blocker, but good to be aware of.

---

## 6. Pipeline stats — All 40,068 at `suspect`, zero email engagement

This is current observed state (not a script bug) but worth noting as a recurring pattern: after bulk NPI import, all leads land at `suspect` with zero outreach. The email engagement query returns empty dict. This is **normal post-import state** — not an error in the query.

The `atlanta_a2a_cycle.py` email tracking query (`Phase 3`, ~line 180-193) checks email_tracking for rows WHERE person_id IN (oliabo_atlanta pipeline). If no email campaigns have been sent, this legitimately returns zero rows. Don't confuse this with a DB connection failure.

**Follow-up insight (Jul 7, 2026):** The pipeline has 27,343 phone numbers but only 23 emails across 40,068 suspects. This isn't a query bug — it's the fundamental pipeline bottleneck. See `references/pipeline-health-jul-7-2026.md` for the full analysis and recommended next steps.
