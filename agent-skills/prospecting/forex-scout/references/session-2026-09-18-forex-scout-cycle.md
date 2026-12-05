# Session 2026-09-18: Forex Scout — Mature Niche Hybrid Approach

## Context
DB size: 3,529 people / 3,465 emails. Mature niche (3000+ threshold met).

## Results
- **10 net-new quality prospects inserted** (IDs 290684336–290684667)
- People: 3,529 → 3,539 | Emails: 3,465 → 3,475

## Sources & Yields
| Source | Checks | Net-new | Notes |
|--------|--------|---------|-------|
| HN broad search (10 queries) | 164 founders | 0 (name discovery only) | All founder names collected |
| GitHub topic search (7 queries) | 70 repos | 0 | All existed in DB |
| Direct repo clones (10 repos) | 10 clones | 0 | All existed — mature niche saturation confirmed |
| HN founder GitHub repos (4 clones) | 4 repos | 3 | Carl Rannaberg, Eryk Napierala, Asim Aslam |
| HN about-field | 164 checks | 1 | Artur Stankevicz (okartur01@gmail.com) |
| HN founder repos from expanded search (2 clones) | 2 repos | 2 | Laura Chirila, Dectrick McGee |

## Key Learnings
1. HN about-field still yields at ~0.5% even at mature scale (NOT zero — update hn-prospecting-pipeline skill)
2. HN founders with 10+ repos are a CO-equal source with GitHub topic search for mature niches
3. Hybrid workflow: HN broad search → GitHub User API (>10 repos?) → clone top repos → extract emails = viable parallel path
4. When GitHub API depletes (remaining=0), HN founders via User API check (1 call each) + clone (0 cost) = 7 of 10 inserts from HN founder path
5. 237 existing forex-scout people lack emails (pipeline backlog issue)

---

## Late-Sep 18 Session (Mature Niche Confirmation, DB=3543+)

### Results
- **1 net-new**: Miles Croxford <hello@milescroxford.com> (ID 290699619) from `m1/go-finnhub` (Go client for stock/forex/crypto market data)
- **0 net-new from GitHub topic repos**: all DB hits (3543 entries = saturated)
- **0 net-new from HN about-field**: all 15+ checked already in DB or empty
- **166 HN founders discovered** (72+94 across 2 broad searches), ~150 already in DB
- **60 GitHub repos searched**, 18 topic + 13 HN founder clones, mostly irrelevant DevOps devs from forks
- **Jarred Taylor alt email** <jarred@jarreds-mini.mynetworksettings.com> also inserted (ID 290643227, second email for existing person)

### Key Data Points
- GitHub API depletes at ~28-30 core calls/session (depends on HN profile checks mixed in)
- GitHub API reset ~10hr from session start
- Mature niche raw-to-insert rate confirmed at ~1.8% (1 net-new from ~60 raw contacts)
- Direct clone + HN founder repo mining is the only viable path when API is depleted
- jtaylortech repos yielded Jarred Taylor (quant finance, 71 repos)

### Pipeline Effectiveness at Mature Scale (DB=3543+)
| Source | Checks | Net-new | Notes |
|--------|--------|---------|-------|
| Reddit/Twitter/YouTube | 3 | 0 | All structurally dead |
| HN broad search | 166 founders | 0 emails | Name discovery only |
| GitHub topic search | 60 repos | 0 | All in DB |
| GitHub clone (topic repos) | 10 | 0 | All in DB |
| GitHub clone (HN founders) | 8 | 0 direct | Yield existing or DevOps |
| HN about-field | 15 | 0 | All in DB |
| **Totals** | ~250+ | **1** | Mature niche confirmed |