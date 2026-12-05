---
name: github-repo-contributor-scouting
description: "GitHub API repo discovery + contributor email extraction"
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# GitHub Repo Contributor Scouting

## Philosophy

When a prospecting domain's known repos are saturated (e.g., blog platforms exhaustively scanned), use the **GitHub Search API** to dynamically discover fresh, unexplored repos. Then extract contributor emails from git commit history — these are people who care enough about the tool to contribute code, meaning they're technically engaged and likely to respond to outreach in adjacent areas (starting a blog, growing readership, monetizing content).

This complements the fixed-repo-table approach in `blog-lead-scouting`.

## Technique Overview

```
GitHub API search → clone repo → git log extract → filter → dedupe → insert
```

### Step 1: Search GitHub API for fresh repos

```bash
curl -s "https://api.github.com/search/repositories?q=eleventy+blog+template&sort=stars&per_page=15" \
  -H "Accept: application/vnd.github.v3+json"
```

**Proven search queries for blog-related repos:**
```
eleventy blog template
jekyll blog theme
hugo blog theme
blog platform language:go
blog platform language:rust
static blog generator
blog starter template
```

Parse `full_name` from results. Check each against your SCANNED set before cloning.

**Pitfall: Guessing org/repo names 404s.** `mmistake/so-simple` → 404 (correct: `mmistakes/so-simple-jekyll-theme`). Always verify via API search or `curl -s -o /dev/null -w '%{http_code}' 'https://github.com/{repo}'` before cloning.

### Step 2: Clone and extract authors

```bash
git clone --depth=100 --quiet https://github.com/{org}/{repo}.git /tmp/clone
git -C /tmp/clone log --all --format='%an|%ae' | sort -u
rm -rf /tmp/clone
```

**Use `--depth=100` not `--depth=50`** — some repos (e.g., SvelteKit) need more depth to surface enough contributors. Some repos need `--depth=200` (VitePress, Wagtail, RSSHub).

### Step 3: Filter for qualified prospects

A qualified prospect has:
- **Real full name** (multi-word, not a single-word handle or ALL-CAPS)
- **Personal email** (not company/bot/noreply domains)
- **Not already in DB** (dedup by first_name + last_name)

**Email regex:** `[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}`

**Filter out:**
- `@users.noreply.github.com` and `@github.com`
- Company domains: `netlify.com`, `vercel.com`, `ghost.org`, `strapi.io`, `wordpress.org`, etc.
- Noreply prefixes: `noreply`, `no-reply`, `donotreply`, `bot`, `support`, `info`
- Handle patterns: single-word names, names with underscores, ALL CAPS

### Step 4: Batch insert into people_unified

```sql
-- Reset sequence first
SELECT setval('people.people_id_seq', (SELECT MAX(id) FROM people.people) + 1, true);

-- Batch insert people with RETURNING via CTE
WITH ins AS (
  INSERT INTO people.people (id, first_name, last_name, source, tags, status)
  VALUES
    (nextval('people.people_id_seq'), 'Jane', 'Doe', 'blog-scout', ARRAY['blogger','github-contributor'], 'new'),
    ...
  RETURNING id, first_name, last_name
)
SELECT id, first_name, last_name FROM ins;

-- Insert emails using captured IDs
INSERT INTO people.emails (person_id, email, source)
VALUES
  (pid1, 'jane@example.com', 'blog-scout'),
  ...
ON CONFLICT DO NOTHING;
```

**Pitfall: `currval()` is SESSION-scoped** — it fails across separate `psql` subprocess calls. Use the CTE `WITH ins AS (... RETURNING id)` pattern to capture all IDs in a single query, then insert emails in a separate batch.

**Pitfall: `DELETE FROM people.emails` is pathologically slow** — the `people.pipelines.email_id` FK causes cascade checks on 205M rows. Avoid bulk deletes of email rows.

### Step 5: Post-insert cleanup

**Enrichment auto-status**: After inserting with `status='new'`, the 5-min enrichment cron auto-updates to `status='enriched'`. Verification checks should accept both.

**FK constraint cleanup**: If you need to delete an invalid entry (e.g., a company name like "Syntactic Sour"), delete from ALL FK-referencing tables first — `people.emails`, `people.tasks`, `people.pipelines`, `people.bios`, `people.urls`, `people.social_profiles`, `people.person_tags` — before deleting from `people.people`. Do NOT use `ON_ERROR_STOP=1` in the cleanup transaction (a failed early statement rolls back everything, leaving the reference intact).

## Proven Repo Categories (by yield)

| Category | Example Repos | Yield Pattern |
|----------|--------------|---------------|
| Jekyll themes | `poole/poole`, `sergiokopplin/indigo` | 15-20 contributors, 40-60% qualified |
| Eleventy starters | `11ty/eleventy-base-blog`, `google/eleventy-high-performance-blog` | 5-20 contributors, 10-40% qualified |
| Go blog platforms | `go-sonic/sonic`, `ngocphuongnb/tetua` | 5-10 contributors, 10-50% qualified |
| StartBootstrap themes | `startbootstrap-clean-blog-jekyll` | 10-15 contributors, 60-80% qualified |

## Reusable Script

See `scripts/blog_scout_github_api_search.py` — a standalone script that searches GitHub API for blog-related repos, clones each, extracts git log authors, filters for real names + personal emails, deduplicates against `people_unified.people`, and batch-inserts via psql CTE pattern.

## Session References
- `references/session-2026-08-25.md` — Full Aug 25 session: 73 prospects from 13 repos, API search queries, email domain breakdown, data quality checks.
