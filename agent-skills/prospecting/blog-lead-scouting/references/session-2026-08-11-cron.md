# Session 2026-08-11 (Cron) — Headless CMS Repo Harvest

## Overview

Cron job session. 38 net-new prospects from 5 fresh GitHub headless CMS repos + WinterCMS. Target was 5-10, exceeded 3.8x.

## Repos Scanned

| Repo | Raw | Qualified | Inserted | Rate | DB IDs |
|------|-----|-----------|----------|------|--------|
| Strapi (`strapi/strapi`) | 55 | 18 | 18 | 33% | 235236321–235236338 |
| Directus (`directus/directus`) | 20 | 10 | 10 | 50% | 235236354–235236360 |
| Payload (`payloadcms/payload`) | 14 | 5 | 5 | 36% | 235236344–235236353 |
| Sanity (`sanity-io/sanity`) | 10 | 4 | 4 | 40% | 235236363–235236366 |
| WinterCMS (`wintercms/winter`) | 12 | 4 | 4 | 33% | 235236379–235236382 |
| Keystone (`keystonejs/keystone`) | 5 | 0 | 0 | 0% | — (dead) |
| **Total** | **116** | **41** | **38** | **35%** | 235236321–235236382 |

## Key Stats

- 116 raw contributors → 38 qualified (33% qualification rate)
- 1 dupe filtered (3% post-dedup dupe rate — near-zero overlap with prior harvests)
- All 6 repos were first-time scans
- Headless CMS repos (Strapi, Directus) outperformed traditional SSG repos

## Strapi Highlights (18)

Akash Santra, Andrei Varapayeu, Andrew Bone, Arthur Moreau, Bassel Kanso, Ben Irvin,
Gonzalo Andres Garcia, Jamie Howard, Jian Zhang, José Luis, Maksim Zhukau,
Mehdi Rezaei, mehmet turac, Nico André, Nuraliev Alirahmon, Pierre Wizla,
Subh aush singh, Vansh Parmar

## Directus Highlights (10)

Alex Gaillard, Alvaro Saburido, Bagus Andreanto, Bryant Gillespie, James White,
Rijk van Zanten, Rob Luton

## Payload Highlights (5)

Alessio Gravili, Jake Fletcher, Kurt Tomlinson, Nate Lentz, Sean Zubrickas

## Sanity Highlights (4)

Bjørge Næss, Eoin Falconer, Jordan Lawrence, Per-Kristian Nordnes

## WinterCMS Highlights (4)

Ben Thomson, Derrick Austin, Luke Towers, Marc Jauvin

## Pipeline Notes

- Cron-mode: used write_file + python3 script.py (per skill guidance)
- psql -t -A with split('\n')[0] parsing worked cleanly
- Per-contributor dupe check via individual psql calls (38 candidates = fast enough)
- No batch SQL needed — individual INSERT + SELECT id per candidate
- Keystone dead — only Emma Hamilton (noreply) and Ben Derham (noreply) at depth=50
- Christian Grøngaard (Sanity) skipped — company email (@sanity.io)
- Damien MATHIEU (WinterCMS) skipped — contact@ role-based email

## Headless CMS as New Category

This session validated that **headless CMS repos are a high-yield category** on par with SSG repos:
- Strapi (18) = second-best single repo ever (behind Cactus at 17)
- Directus (10) = solid HIGH yield
- Near-zero dupe rates with prior SSG-focused harvests

Future sessions should prioritize unscanned headless CMS repos:
- `payloadcms/payload` (scanned — MEDIUM)
- `directus/directus` (scanned — HIGH)
- `strapi/strapi` (scanned — HIGH)
- `sanity-io/sanity` (scanned — MEDIUM)
- Candidate for next session: `keystonejs/keystone` (DEAD at --depth=50, try --depth=200?)
- Candidate for next session: `getkirby/kirby` (PHP flat-file CMS)
- Candidate for next session: `processwire/processwire` (PHP CMS — 2 contributors at depth=50, likely dead)
