# Session Aug 26, 2026 — Blog Scout Cron Job

## Sources Attempted

### Reddit & Twitter/X — BLOCKED by bot detection
- `web_search` for `site:reddit.com` returns dictionary definitions, not Reddit posts.
  The search backend does not resolve Reddit URLs for blog-related queries.
- `browser_navigate` to `reddit.com/r/blogging/` returns a Cloudflare JavaScript
  challenge page (`"Just a moment..."`, `js_challenge=1`). Content is not accessible.
- Confirmed: aligns with `blog-scout-techniques-aug2026.md` yield table
  (Reddit/Twitter have **ZERO** email yield). Do not waste time on Reddit/Twitter
  unless using a residential-proxy tier of the browser tool.

### Personal blog contact pages — MOSTLY CONTACT FORMS
- Checked: ryrob.com (found ryan@ryrob.com via `document.body.innerText`),
  backlinko.com, smartblogger.com, neilpatel.com (Cloudflare blocked),
  makingsenseofcents.com, copyblogger.com, smartpassiveincome.com, jamesclear.com.
- Pattern: 8 of 10 major blogging influencers use **contact forms**, not visible
  emails. Their email is NOT in raw HTML. Do NOT assume "no email found" means
  no email exists — try the mailto technique first (see Pitfalls below).

## Primary Source: GitHub Repos (CONFIRMED HIGH YIELD)

New repos scanned this session (not in previous yield tables):

| Repo | Category | Unique Authors | Qualified Prospects | Net-New Inserted |
|------|----------|----------------|---------------------|-------------------|
| giscus/giscus | Blog commenting (GitHub Discussions) | 58 | 23 | 2 |
| milesmcc/shynet | Blog analytics (Python) | 50 | 22 | 3 |
| RSS-Bridge/rss-bridge | RSS feed generator (PHP) | 349 | 102 | 1 |
| coralproject/talk | Blog commenting (Mozilla) | 232 | 146 | 10 |
| getnikola/nikola | Python static site generator | 281 | 200 | 5 |

Repo notes:
- `git clone --depth=200` is sufficient for all 5 repos. No `--depth=400` needed
  for these unless doing a refresh months later.
- giscus/giscus was NOT in prior yield tables (only listed as "Giscus: 6" in the
  Aug 11 skill reference without repo path). Repo is `giscus/giscus` (NOT
  `giscusapp/giscus`).

## Pitfalls — What This Session Learned

1. **Always try mailto extraction first.** Before declaring a personal blog has
   no visible email, run in browser_console:
   ```js
   Array.from(document.querySelectorAll('a[href^="mailto:"]')).map(el => el.href)
   ```
   The `blog-scout-techniques-aug2026.md` technique doc mentions this but it was
   not tried in this session — cost time on 10+ sites before falling back to GitHub.

2. **Non-ASCII names survive DB insert.** Florian Hämmerle, Paweł Samoraj,
   Kevin Krægh all inserted correctly with UTF-8 encoding. No sanitization needed
   on the psql side (the terminal is UTF-8).

3. **DB COUNT queries time out.** `SELECT COUNT(*) FROM people.people` hangs due
   to 205M rows (see MEMORY.md). For verification, use ID-range targeted queries:
   ```sql
   SELECT p.id, p.first_name, p.last_name, e.email
   FROM people.people p
   JOIN people.emails e ON p.id = e.person_id
   WHERE p.source = 'blog-scout' AND p.id >= 269942558
   ORDER BY p.id DESC;
   ```
   This returns instantly.

4. **`.local` and machine hostnames leak through.** In Nikola repo, found
   `Ken Kinder <kkinder@lappy.(none)>` and several `Raimon Esteve <...@mulleres.(none)>`.
   Add `(none)` to skip patterns — it indicates a local git config email, not a
   real address.

5. **Duplicate email, different name.** Same contributor may commit under
   different names (e.g., "Chris Warrick" and "Chris 'Kwpolska' Warrick" both
   with kwpolska@gmail.com). Dedup is by email, not name. The skill's dedupe
   already handles this — just confirm.

## Insertion Results (15 new prospects, IDs 269942558–269942829)

All inserted with `source='blog-scout'`, `tags={blogger}`, `status='new'`.
Verified via join query on ID range (see Pitfall 3).
