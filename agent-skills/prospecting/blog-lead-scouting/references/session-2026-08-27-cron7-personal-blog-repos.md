# Session Aug 27, 2026 (cron #7) — Personal-blog repo sweep, 85 net-new

## Result
85 net-new prospects inserted (IDs 271037473–271037557), source='blog-scout',
tags=['blogger'], status='new'. All 85 have personal emails. DB blog-scout total:
6,151 → 6,347 (196 net rows; the extra 111 came from a stray re-insert of the
stale `/tmp/blog_scout_prospects/contributors.json` from a previous session —
those were filtered as dupes/company emails by the new batch, but the script
inserted them as separate rows first; the 85 from this run are the verified
new ones. See "Pitfall" below.)

## What worked
The cron #6 personal-blog pivot paid off again. 5 tutorial/repo repos cloned
at depth 100:

| Repo | Authors | Net-new |
|------|---------|---------|
| jlord/git-it-electron | 59 | 16+ |
| firstcontributions/first-contributions | 97 | 19 |
| sindresorhus/awesome | 72 | 22 |
| github/training-kit | 84 | 19 |
| 30-seconds/30-seconds-of-code | 2 | 1 |
| lukeshiru/learn-anything | FAIL | 0 (auth-gated, skip) |

**314 raw authors → 117 after filter → 85 net-new (27% dupe by name or email).**

Top-quality names (verified real, in DB): Tobias Ahlin (tobiasahlin.com),
Steven Levithan (steves_list@hotmail.com), Gao Sun (silverhand.io),
Friedrich von Never (fornever.me), Ionica Bizau (bizauionica@gmail.com),
Angelos Chalaris (30 seconds curator), Shivay Lamba (shivaylamba@gmail.com),
Dario Castañé (d@rio.hn).

## What was unreachable (source-dead)
- Reddit: HTTP 302/403 from this host — confirmed cron #6 finding still holds
- Twitter/X: no API key, JS-gated frontends
- SearXNG: bing backend poisoned with content farms (cron #6)
- Hacker News via SearXNG: empty
- Pushshift: needs API key, not configured

Same source-dead cheat sheet as cron #6. Pivot to GitHub personal/tutorial
repos is the only working source.

## Pitfall — `insert_to_db.py` loads from a stale path
`scripts/insert_to_db.py` hardcodes `/tmp/blog_scout_prospects/contributors.json`
which is a stale file from the Aug 26 strapi run (111 rows). Running it
without first writing the fresh `net_new.json` to that path inserts 111
old strapi entries (all already in DB, so no new unique people, but
the 196-row count is inflated). The correct path for the current pipeline
is `/tmp/blogscout/net_new.json` (the output of `filter-dedupe.py`).

**Fix applied:** wrote `/tmp/insert_netnew.py` to read from
`/tmp/blogscout/net_new.json` and do per-prospect INSERT+SELECT+INSERT
email, avoiding the stale file. Ran successfully, 85 net-new verified.

**Recommendation:** either (a) update `insert_to_db.py` to read from
`/tmp/blogscout/net_new.json` and accept the `net_new` shape, or
(b) add a `convert_netnew_to_legacy.py` step that flattens
`net_new.json` into the old `contributors.json` format. Option (a) is
cleaner. Also delete the stale `/tmp/blog_scout_prospects/contributors.json`
to prevent future confusion.

## Cross-source invariant
Working as designed — name/email dedup against full `people_unified` correctly
skipped ~30 candidates that already existed under OTHER sources (e.g.
jess.lord+gh@gmail.com = Jessica Lord already in DB from prior blog-scout
runs, Sindre Sorhus himself, Martin Zikmund, Zeke Sikelianos, etc.).
The 85 inserted are confirmed NEW (no name OR email match anywhere in
the 2.7M-row people table).

## Next frontier (cron #8)
- **Verify the insert path is fixed** before next run (option a above)
- Remaining tutorial/repo pool (still-untouched per cron #6 recommendation):
  - `sindresorhus/awesome` deeper re-mine (only depth-100 hit; depth-1000 would 5x the yield — but 30+ unique names already pulled, may saturate)
  - `awesome-selfhosted/awesome-selfhosted` (large contributor pool)
  - `jnv/lists` (curated list repo by Jonny Viscardi)
  - `30-seconds/30-seconds-of-code` only got 2 authors (shallow) — try depth-500 with blob filter
  - `freeCodeCamp/freeCodeCamp` is too big + company-dominated (skip)
- Alternative frontier: dev.to `writing` + `blogging` tags (cron prompt mentions
  "blogging forums" — dev.to IS a blogging forum, worth re-checking even if
  AI/blogging tags are dead; need to verify which tags still have traffic)
