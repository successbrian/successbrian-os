# Blog Scout — Aug 14 session (fediverse / analytics / podcast-comment frontier)

## Outcome
12 fresh repos, 3 new untapped categories → **54 net-new** (10 name dupes, 4 email dupes skipped).
DB IDs 236860710–236860767, `source='blog-scout'`, `tags=['blogger']`, `status='new'`.

## Repos scanned (yield = net-new inserted)

| Repo | Category | Net-new | Verdict |
|------|----------|---------|---------|
| pixelfed/pixelfed | fediverse photo (content creators) | 22 | **HIGH — best new find.** Rich personal-email pool, 0% email dupe |
| friendica/friendica | fediverse social | 15 | **HIGH.** Strong European contributor pool |
| allinurl/goaccess | web log analytics | 12 | MEDIUM-HIGH |
| Countly/countly-server | web analytics | 10 | MEDIUM-HIGH (@count.ly filtered) |
| LemmyNet/lemmy | link aggregator/forum | 4 | LOW-MEDIUM (bot-dominated at depth=200) |
| podlove/podlove-publisher | WordPress podcast plugin | 3 | MEDIUM |
| ArtalkJS/Artalk | blog comment system | 3 | MEDIUM |
| imaegoo/twikoo | blog comment system | 1 | LOW (solo) |
| misskey-dev/misskey | fediverse microblogging | 0 | DEAD (bot/handle-dominated) |
| Automattic/pocket-casts | podcast app | 0 | BLOCKED (auth-gated) |
| bbpress/bbpress | forum | 0 | DEAD (all @git.wordpress.org) |
| swetrix/swetrix | analytics | 0 | DEAD (pseudonym only) |

## New category validated
**Fediverse / ActivityPub is the highest-yield untapped frontier** for content-creator
leads (pixelfed + friendica = 37 net-new, near-zero overlap with prior SSG/CMS harvests).
Next targets for future runs: Mastodon already done; try GoToSocial, Hubzilla, BookWyrm,
Mbin (kbin fork), PeerTube, and more fediverse/ActivityPub repos before they saturate.

## Pitfalls (all seen live this session)
- **Email artifacts to drop:** `.local` / `.arpa` (invalid, e.g. `abhishek@...-macbook-air-2.local`,
  `jakobus.schuerz@home.arpa`), `spamgourmet.com` (disposable), `.edu` / `.ac.in` / `.ac.uk` /
  `.epfl.ch` / `.gtu.ge` (institutional), and project-org domains (`@count.ly`, `@prosoftcorp.com`,
  `@solita.fi`, `@magenta.dk`).
- **Name artifacts:** `Dr.`/`Mr.`/`Ms.` honorifics in git author name (`Dr. Tobias Quathamer`);
  trailing single-letter initials (`Felipe Espinosa C.`, `Umit Coskun Aydinoglu`); single-letter
  last names (`Daniele B`, `Gerardo O`, `Marcus F.`, `Meghana M R`); pseudonym first names
  (`Blue Mouse`, `Rm Yakovenko`).
- **`people.emails` unique constraint is `(person_id, email)`, NOT `email`** — the same email can
  live on multiple people rows, so `ON CONFLICT (person_id, email) DO NOTHING` does NOT prevent a
  cross-person email dupe. Always check `SELECT person_id FROM people.emails WHERE email=%s` first.

## Reusable assets (in this skill)
- `scripts/github_blog_repo_harvest.py` — clone → `git log --format=%an|%ae` → filter → `harvest.json`.
  Edit `REPOS` + `DEPTH` and run as a file (cron-safe, no pipes).
- `templates/blog_scout_insert.py` — psycopg2 parameterized insert with email-level + name-level
  dedup. Connects over the unix socket as `successbrian` (peer auth, no password). psycopg2
  sidesteps every psql string-parsing pitfall (RETURNING id multi-line output, `-t -A`, unicode/quote
  escaping) and maps a Python `list` → `text[]` for `tags` automatically.
