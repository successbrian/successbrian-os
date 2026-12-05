# Session 2026-09-02 — Fresh Personal-Blog Repo Harvest, Batch 2 (Round 15)

## Result
- **7 net-new clean** inserted (IDs 287034512–287034518), source `blog-scout`,
  tags `['blogger']`, status `new`, `created_date=now()`.
- `primary_email` backfilled via separate psql UPDATE (in-script backfill STILL
  broken — see pitfall below, 5th session running).

## Method (rotation of round 14's "next run")
Took `fresh_repos.json` (208 repos), identified the 41 already cloned in round 14
(dirs present in /tmp/blogscout), selected the NEXT ~40 uncloned repos (prioritized
`.github.io` / `portfolio` / `blog` / personal-domain names), cloned at `--depth=50`
(small engines 100), extracted `git log --format='%an|%ae'`, ran the skill's
filter-dedupe + insert-netnew stages.

39 cloned OK + 1 timeout (`jwt625/jwt625.github.io` — clone hangs >90s, skip it).
126 raw author lines → 15 filtered candidates → **7 net-new → 7 inserted**.

## Net-new inserted
| ID | Name | Email | Repo |
|----|------|-------|------|
| 287034512 | Anothai Vichapaiboon | anothai.0978452316@gmail.com | TaiChi112/Personal-Profile-Prototype |
| 287034513 | Carolina Soares | m.carolina.soares1@gmail.com | MariaCarolinass/carolinasoares.dev |
| 287034514 | Dmitry Kosarev | kosarevDM@gmail.com | cgoldberg/cgoldberg.github.io |
| 287034515 | Johannes Konings | johannes.konings@outlook.com | JohannesKonings/JohannesKonings.github.io |
| 287034516 | Nicolas Martignoni | nicolas@martignoni.net | martignoni/blog.martignoni.net |
| 287034517 | Santiago Zarate | santiago@zarate.co | foursixnine/foursixnine.github.io |
| 287034518 | Yoav Goldberg | yoav.goldberg@gmail.com | Jottgfg/yoavg.github.io |

## Pitfalls (important)
1. **DO NOT run `/tmp/blogscout/filter-dedupe.py` — it is a STALE copy** (7974 bytes,
   dated Aug 27, different from the skill's 8541-byte version). Running `python3
   filter-dedupe.py` from inside /tmp/blogscout picks up that stale file, which reads
   a DIFFERENT/older input and emitted 528 candidates from long-dead repos
   (sindresorhus/awesome, github/training-kit, jnv/lists) → polluted net_new.json.
   **Always invoke the skill's scripts by absolute path:**
   `python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/blog-lead-scouting/scripts/{filter-dedupe,insert-netnew}.py`
2. **`jwt625/jwt625.github.io` clone hangs** (>90s, then >120s) — likely a large or
   corrupted repo. Add to a skip-list, do not retry.
3. **in-script `primary_email` backfill STILL broken** (insert-netnew.py reports
   "Backfilled 7" but leaves `primary_email` NULL — the UPDATE is never committed
   because `conn.close()` runs without a 2nd commit). Run the separate UPDATE:
   ```sql
   UPDATE people.people p SET primary_email = e.email
   FROM people.emails e
   WHERE p.id = e.person_id AND p.source='blog-scout'
     AND p.id BETWEEN <lo> AND <hi> AND p.primary_email IS NULL;
   ```

## Next run (rotation)
- `fresh_repos.json` now has ~127 repos still uncloned (208 − 41 round14 − 40 this
  run). Continue rotating the next ~40 uncloned, prioritizing `.github.io` /
  personal-domain / `blog` names.
- The tail of fresh_repos.json drifts into newsletters/tools/themes (lower ICP) —
  once personal blogs are exhausted, re-run `discover_fresh.py` with round 14's
  suggested NEW topics: `topic:personal-blog`, `topic:blogging-platform`,
  `topic:notes`, `topic:digital-garden`, `topic:zine`, `topic:essay`.
- Net-new rate is dropping (round 14: 16, this run: 7) as personal-blog niche
  saturates — discovery of genuinely fresh repos is now the binding constraint.
