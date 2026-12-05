# HN newstories Feed + GitHub Commit Extraction — Sep 20 Session

## Context

When both Podcast RSS (13,200+ leads, saturated) and licensing boards (535K+ leads,
all portals down) are exhausted, the **only confirmed net-new channel** is
**HN newstories feed + GitHub commit email extraction**, writing to
`ecosystem_central.lead_scraper.oliabo_leads` with source `general-scout:showhn-github-fresh`.

The HN Algolia *search* API (`search?tags=story&query=...`) is now saturated for standard
Show HN queries — the same 130 stories appear every run with all candidate emails already
in the DB. The HN Firebase *newstories* feed (`newstories.json`) returns the **freshest**
~500 stories, typically containing 58 Show HN entries per fetch.

## Why This Works

- HN newstories changes every ~5 minutes — fresh Show HN posts from founders who haven't
  been scouted yet.
- Show HN story URLs frequently contain GitHub repo links — extract the GitHub username
  from the URL, then fetch commit author emails via `api.github.com/search/commits?q=author:{handle}`.
- GitHub commit author emails are the developer's real git config email — 100% verifiable.

## Session Results (Sep 20, 09:40–09:44 CDT)

| Metric | Value |
|--------|-------|
| HN newstories fetched | 500 story IDs |
| Show HN stories found | 58 |
| GitHub users checked | 19 (those with GitHub URLs in their Show HN post) |
| Candidates collected | 5 (passed all in-memory guards) |
| Candidates rejected (business-name/person-name/email) | 7 |
| Already in DB (cross-join guard) | 1 |
| **Leads inserted** | **4** |

### Leads Inserted
```
Philipp Dubach <phdubach@pm.me>       — source: general-scout:showhn-github-fresh
Sebastian Korotkiewicz <skorotkiewicz@gmail.com>
Leo Zhang <ring_lochid@outlook.com>
Thomas Ejembi <ejembithomas61@gmail.com>
```

### Dedup Detail
The 1 deduped candidate was `Yevhenii Hyzyla <hyzyla@gmail.com>` — already inserted
on Sep 19 via the `general-scout:showhn-github` source. The cross-join guard on email
correctly caught the duplicate.

## Script

`/tmp/gs_hn_gh_newstories.py` — standalone, no long-lived DB connection.
Key fix vs the original `gs_showhn_github_sep20.py`:

```python
# OLD (broken): one long-lived conn across the entire loop → SSL drops after ~7 min
conn = get_connection()
for story in stories:
    gh_commit_email(...)  # 7s sleep each = SSL timeout on idle conn
    insert_lead_batch(conn, ...)  # fails silently

# NEW (fixed): fresh connection per batch — no idle timeout
def insert_lead_batch(leads):
    for attempt in range(3):
        conn = None
        try:
            conn = get_connection()  # fresh conn each call
            ...
        except (psycopg2.OperationalError, OSError):
            time.sleep(5)
```

### Rate Limiting
- HN newstories: no rate limit (Firebase public API)
- GitHub commits search: 10 req/min unauthenticated (7s sleep between calls)
- HN item fetch: 1 req at a time, negligible rate limit

### Timing
~4 min total for 500 newstories + 19 GitHub checks at 7s each = ~2 min GitHub,
~2 min HN processing.

## oliabo_leads Insert Pattern

```sql
-- Uses a temp staging table + two dedup guards enforced by trigger + SQL:
CREATE TEMP TABLE _gs_staging (full_name TEXT, email TEXT, source TEXT, source_url TEXT);
TRUNCATE _gs_staging;
INSERT INTO _gs_staging VALUES (%s, %s, %s, %s);  -- via executemany

INSERT INTO lead_scraper.oliabo_leads
    (full_name, email, source, source_url, created_at)
SELECT s.full_name, s.email, s.source, s.source_url, NOW()
FROM _gs_staging s
WHERE NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads o WHERE o.email = s.email)
  AND NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads o
                  WHERE o.full_name = s.full_name AND o.email = s.email);
```

The DB trigger `trg_guard_oliabo_leads_insert` (BEFORE INSERT) enforces the same
business-name keyword guard at INSERT time as a final safety net.