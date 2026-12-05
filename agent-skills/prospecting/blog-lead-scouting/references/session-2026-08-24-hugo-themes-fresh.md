# Blog Scout — Aug 24, 2026 (Hugo/Hexo theme repos, fresh batch)

## Repos scanned (all fresh — none previously harvested)

| Repo | Depth | Raw authors |
|------|-------|-------------|
| kakawait/hugo-tranquilpeak-theme | 150 | 48 |
| athul/archie | 150 | 39 |
| lukeorth/poison | 150 | 38 |
| nanxiaobei/hugo-paper | 200 | 33 |
| next-theme/hexo-theme-next | 200 | 17 |
| vividvilla/ezhil | 150 | 12 |
| halogenica/beautifulhugo | 150 | 7 |
| thegeeklab/hugo-geekblog | 150 | 3 |

## Yield

- 197 raw authors → 92 after name/email filter → 64 net-new → **54 inserted** (10 curated drops)
- DB IDs 263345066–263345119, `source='blog-scout'`, `tags=['blogger']`, `status='new'`
- Verified via JOIN: 54 people + 54 emails, clean

## PITFALL — within-batch email dedup (recurring)

`filter-dedupe.py` checks name+email dupes against the **DB only**, never against the
current batch. Two contributors sharing one email but differing by name string both pass
as "net-new" and create **two people rows** (the email `ON CONFLICT DO NOTHING` suppresses
only the second email). Manifestations seen:
- Accent variant: `Thibaud Lepretre` / `Thibaud Leprêtre` (same `thibaud.lepretre@gmail.com`)
- Middle-initial variant: `Luke C. Orth` / `Luke Orth` (same `lorth001@gmail.com`)
- Reversed name: `Ji Jia` / `JiaJia Ji` (first seen Aug 13)

**Fix:** add a `seen_emails` set-dedup guard at the insert stage — skip any candidate whose
lowercased email was already inserted this batch — so each email maps to exactly one person row.

## Curated drops (10)

- **Pseudonym:** "Cloud Strife" (Final Fantasy character)
- **In-batch name dupes:** "Luke C. Orth"/"Luke Orth", "Thibaud Lepretre"/"Thibaud Leprêtre"
- **Company/institutional emails (7):** @monivent.se, @dr.dk, @helsinki.fi, @cc.in2p3.fr, @thegeeklab.de, @rasterra.nl, @comm-it.it — all added to `filter-dedupe.py` COMPANY_EMAIL regex

## Notable finds

- Jeff Geerling (geerlingguy@mac.com) — tech/self-hosting YouTuber
- Pierre Bourdon (delroth@gmail.com) — Dolphin emulator dev
- Emanuel Calvo (3manuek@gmail.com) — PostgreSQL contributor
- Athul Cyriac Ajay (athul8720@gmail.com) — author of `archie` Hugo theme

## Working pipeline files (live in /tmp/blogscout/, ephemeral)

- `clone-extract.py` (stage 1) — clone + `git log --format='%an|%ae'` → `raw_authors.txt`
- `filter-dedupe.py` (stage 2) — filter bots/company/garbage, DB name+email dedupe → `net_new.json`
- `insert-netnew.py` (stage 3) — psycopg2 `RETURNING id` insert, curated session drops

Pattern is fully documented in SKILL.md and reusable; files are disposable.
