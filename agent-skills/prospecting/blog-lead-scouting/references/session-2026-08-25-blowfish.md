# Blog Scout Session — 2026-08-25 (cron)

## Summary
9 net-new prospects, all from **nunocoracao/blowfish** (Hugo theme). DB IDs 267301637–267301645.

## Technique
GitHub blog-platform repo harvest: `git clone --depth=100`, `git log --format='%an|%ae' | sort -u`, filter bots/noreply/handles/company emails, dedup vs DB by email + (name, source='blog-scout').

## Repos scanned (8)

| Repo | Raw authors | Qualified | Net-new | Verdict |
|------|-------------|-----------|---------|---------|
| nunocoracao/blowfish | 93 | 9 | **9** | FRESH GOLDMINE — Hugo theme, end-user contributor pool, 0% dupe, all personal emails |
| onwidget/astrowind | 30 | 8 | 0 | All 8 email-dupes (theme-repo saturation) |
| mmistakes/so-simple-theme | 21 | 7 | 0 | All 7 email-dupes |
| vercel/nextjs-subscription-payments | 34 | 0 | 0 | All @vercel.com company emails |
| ixartz/Astro-boilerplate | 9 | 0 | 0 | Dead (company/bot dominated) |
| hugo-fixit/FixIt | 4 | 0 | 0 | Dead (company/single-name) |
| hugo-toha/toha | 17 | 2 | 0 | ALREADY HARVESTED (dupes at IDs 263429xxx) — not in yield table, skip |
| mivinci/hugo-theme-minima | 18 | 2 | 0 | ALREADY HARVESTED (dupes at IDs 263429xxx) — skip |

## Net-new prospects (blowfish)

| First | Last | Email |
|-------|------|-------|
| André | Plöger | andre.ploeger@gmx.de |
| Diego | Zamboni | diego@zzamboni.org |
| Gian | Luca Decurtins | gian.luca.decurtins@pm.me |
| Kamil | Sijko | kamil@sijko.pl |
| Mariusz | Bialonczyk | manio@skyboo.net |
| Nick | Kocharhook | nick@kocharhook.com |
| Phillip | Whittlesea-Clark | pw.github@thega.me.uk |
| Ragnar | Wisløff | ragnar@wisloff.no |
| Robert | Randall | robert@randall.ch |

## Company/invalid email drops this session
- @meilleursagents.com (Nathan Abondance — Meilleurs Agents real estate)
- @carbonre.com (Alex Haslam)
- @structegra.eu (Daniel Wagner)
- @gitlab.com (Evan Read)
- @cqse.eu (Martin Pöhlmann)
- chius@chius-macbook.local (Yao Chius — invalid .local hostname)

## Notes
- Theme-repo category is now clearly saturated (astrowind + so-simple-theme = 100% dupe).
- blowfish was NOT in the yield table — it is a popular Hugo theme that slipped through prior passes; other popular Hugo themes (toha) may similarly be either harvested or still fresh. Verify against DB before trusting "next targets".
- insert path: single psql session, setval(seq, MAX(id)) then INSERT ... nextval, then DO block matching id back by (first,last,source) and inserting email. 0 orphans.
