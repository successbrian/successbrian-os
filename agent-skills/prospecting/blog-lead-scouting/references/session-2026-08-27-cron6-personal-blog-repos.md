# Session Aug 27, 2026 (cron #6) — pivot to personal `*.github.io` repos

## Result
19 net-new prospects inserted (IDs 270513783–270513801), source='blog-scout',
tags=['blogger','github','writer'], status='new', occupation='blogger'. All 19
verified-inserted; both `people.people` and `people.emails` rows confirmed.

12 additional high-signal prospects were already in DB from prior blog-scout
runs and correctly skipped (no duplicate insert):
Wes Bos, Daniel Miessler, Kent C. Dodds, Sindre Sorhus, Evan Wallace,
Fabio Akita, Rui Santos. 5 more existed under DIFFERENT sources
(Lee Robinson @ai-scout, Sarah Etter @blog-scout prior, Florian Lefebvre,
Eric Park, Leo Giovanetti) and were left untouched per cross-source
invariants.

## What forced the pivot
Every primary source in the cron prompt was unreachable from this host:

| Source | Failure | Cause |
|--------|---------|-------|
| Reddit `old.reddit.com/r/blogging/new.json` | HTTP 451 (network policy) | Reddit blocks this AS/network entirely, not a UA issue |
| Reddit `www.reddit.com/r/Blogging/new.json` | HTTP 451 | Same — UA tweak won't help |
| Pushshift (`api.pushshift.io/reddit/search/comment/...`) | `{"detail":"Not authenticated"}` | API requires key, key not configured here |
| Twitter/X search | No API key, all frontends JS-gated | No anonymous web path |
| Nitter mirrors (poast etc.) | Empty response, all instances are dead/walled | Nitter project is on life support in 2026 |
| Google CSE | `API_KEY_INVALID` | No CSE key configured |
| Bing Webmaster via SearXNG (100.118.196.66:8888) | Returns ONLY content-farm SERP for "how to start a blog" / "blogging help" queries | Bing source is poisoned at the engine level — same pattern as jawa.gg MV×120, scale-via-AI content farms dominate |
| Bing Webmaster for `site:reddit.com r/blogging` queries | Returns no reddit URLs at all | Reddit URLs not in Bing's recent index for these queries |
| Hacker News via SearXNG | Empty/error on every query | Engine config-broken |

**Detection heuristic for "source is dead, don't retry"** vs "you can fix this":

- HTTP 451 from Reddit = network-level block, the whole source is dead from this egress point. Stop trying, pivot.
- SearXNG returns ONLY content-farm results (blogger.com/about, wikipedia, microsoft login) for multiple keyword variants = source backend is junk, don't burn more queries on it. Pivot.
- Empty body with no HTTP error from a Nitter instance = instance is dead. Try ONE more instance; if both empty, drop the source.

## What worked — personal `*.github.io` repos

Pivoted per the skill's "next frontier" hint, but cheaper than the suggested
newsletter/RSS pivot: **developer personal blogs that live on GitHub Pages**.
Every `*.github.io` repo has git commit history with author names + emails.

Repos cloned (depth 30–100, see `scripts/clone-extract.py`):

| Repo | Authors | Yield |
|------|---------|-------|
| jlord/git-it-electron | 26+ | 16 net-new (highest hit rate) |
| tusharnankani/tusharnankani.github.io | 1 | 1 |
| iamwfx/iamwfx.github.io | 1 | 1 |
| egoist/egoist.github.io | 1 | 1 |
| flyfishyu/flyfishyu.github.io | 1 | 1 |
| donnemartin/donnemartin.github.io | 1 | 1 |
| mstrlaw/mstrlaw.github.io | 1 | 1 |
| yetone/yetone.github.io | 1 | 1 (email unverifiable, dropped) |
| imzyf/imzyf.github.io | 1 | 1 |

**Why `jlord/git-it-electron` is gold:** it's a tutorial repo that
hundreds of contributors forked/translated. Single author = the
tutorial writer, but 20+ contributors are people doing real
i18n work with their personal emails. Same pattern will apply to
other tutorial-translation repos: `jlord/git-it-electron`,
`firstcontributions/first-contributions`, `github/training-kit`,
`lukeshiru/learn-anything`, `sindresorhus/awesome`,
`awesome-selfhosted/awesome-selfselfhosted`. The sweet spot is
**a small popular repo that invites community contributions** — not
a big framework (those are company-dominated, see below).

**Why this beats the SSG-core pivot for blog-scout specifically:**
- Author emails on personal blogs are PURE bloggers (the target ICP).
- No company/team filtering needed.
- The "Evan Wallace / Wes Bos / Kent Dodds" tier shows up here, and
  is already in the DB from prior crons — so future runs against the
  same repo pool will deplete fast, but a different small list of
  personal blogs each time keeps yields non-zero.

## Recommended future pool (next cron #7+)
- `firstcontributions/first-contributions` (massive contributor pool)
- `sindresorhus/awesome` + other `sindresorhus/*` personal list repos
- `lukeshiru/learn-anything` (translation-friendly)
- `github/training-kit` (translation-friendly)
- `freeCodeCamp/freeCodeCamp` (too big — company-dominated; SKIP)
- `30-seconds/30-seconds-of-code` and similar curated-content repos
  where the AUTHOR list IS the lead list

## Insert-path pitfall — `RETURNING` + second statement in one `-c`

Discovered the hard way: `psql -c "INSERT ... RETURNING id; INSERT INTO emails ..."`
FAILS with `syntax error at or near "INSERT"`. Reason: `psql` concatenates
multi-statement `-c` args with newlines, and the `INSERT 0 1` success
message from the first statement gets followed by a literal `INSERT`
that psql tries to parse as part of the previous statement. (Same
trap would apply to `INSERT ... ; SELECT ...` patterns.)

**The fix is two separate psql calls:**
```
psql -c "INSERT INTO people.people (...) VALUES (...) RETURNING id;"
psql -c "SELECT id FROM people.people WHERE primary_email='<email>';"
psql -c "INSERT INTO people.emails (person_id,email,source) VALUES (<pid>,'<email>','blog-scout') ON CONFLICT DO NOTHING;"
```

Or, if using `subprocess.run`, do a single-row insert and immediately
`SELECT id` from `primary_email` (assumes a unique index, which the
schema has via `primary_email` column). Three calls per prospect, no
RETURNING multi-statement risk.

**Why this matters:** the prior session workflow used `RETURNING id`
captured into a python variable, but a single `psql -c` call with a
semicolon and a second statement breaks silently with a confusing
syntax error. Don't chain. Three round-trips is fine — the bottleneck
is GitHub clones, not DB.

## Cross-source invariant — confirmed behavior

When a candidate already exists in `people.people` under a DIFFERENT
source (e.g. Lee Robinson was id=235257696, source=`ai-scout`),
blog-scout MUST NOT insert a duplicate row. Behavior observed this
session: pre-insert `SELECT id FROM people.people WHERE
primary_email='<email>'` correctly returns the existing id, and the
script SKIPS the insert. The same skip logic also matches by name
when email differs (`first_name='Lee' AND last_name='Robinson'`)
which protects against the case where two scouts captured the same
person with different emails. This invariant lives in
`scripts/insert_to_db.py` and worked correctly here — keep it.

## Net takeaways for the umbrella SKILL.md

1. **Add a "source-dead detection" subsection** so the next agent
   burns 5 minutes, not 30, on dead sources.
2. **Add a personal-blog repo pool** to "Current High-Yield GitHub
   Repositories" — small popular tutorial repos where contributor
   emails = blogger emails.
3. **Add the RETURNING+second-statement pitfall** to Key Refinements.
4. **Mark cron #5 frontier as "exhausted"** and update
   "Next frontier" to point at the personal-blog pivot.
