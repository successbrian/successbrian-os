# Cycle 69 (Aug 24, 2026) — Retail covered-call/wheel/theta-gang sweep

**Result: 27 net-new** (DB 1386 → 1413, emails 1362 → 1389).

8 retail search angles (`covered call options`, `wheel strategy options`,
`cash secured put`, `poor man's covered call`, `iron condor`, `theta gang`,
`options trading bot python`, `thetagang`) → 103 unique repos → all cloned
(`--depth 100`, 0 clone errors) → 99 author-emails after filters → 42 clean
first+last recoveries → 15 dup-by-email (batch `IN()`) → **27 net-new inserted**.

## High-yield angle this cycle: `thetagang` / `theta gang` (bare repo name search)
`brndnmtthws/thetagang` (the canonical Python theta-gang package) yielded a rich
multi-contributor pool: Brenden Matthews (author), Scott Coates, Ben Lin, plus
adjacent repos `chrisdamba/thetagang-analytics`, `HoldenMalinchock/thetagang-calc`,
`johannesg/theta-gang-sweden`, `kells1986/LearningThetaGang`, `clmrie/theta-gang`,
`lrx0/Thetabot` (Ryan Li, Matt Peng). This single angle gave ~10 of the 27.
**Re-mine `thetagang` + bare `theta gang` name search every cycle** — unlike the
quant libraries, this pool is retail-first and still has fresh contributors.

## Notable name recoveries (handle/email → full name)
- Ryan Bacastow ← `rmb2323@gmail.com` (RyanBacastow/covered_call_calculator)
- Pranay Srivastava ← `pranay.srivastava@live.com` (git name was joke "Captain Archer")
- Cosimo Nocentini ← `nocentini.cosimo@gmail.com` (reversed local-part)
- Carter Zieminick ← `carterzieminick@gmail.com`
- Marie Clement ← `marieclement172@gmail.com`
- Kushal Azza / Nagnath Sherikar / Pieter Stanton / Tomoki Fukazawa / Sher Shah — all
  DUP (already in DB from prior cycles), so handle-recovery dedup still essential.

## Dup-by-email already in DB (skip list — 15 this cycle)
Lukas Çakıcı, Utku Kaya, Chris Marsh, Laurence Jin, Josiah Falde, Ashraf Yaghi,
Knox Matthews, Jayadev Rana, Kushal Azza, Nagnath Sherikar, Pieter Stanton,
Tomoki Fukazawa, Sher Shah, Kenny Chan, Major Hayden.

## Garbage/bot filters applied (skipped)
- Bot identities: `Cursor Agent` (cursoragent@cursor.com), `Claude`
  (claude@anthropic.com), `Hermes Agent` (a Hermes-authored commit).
- Single-token / no-surname: kbrovibes, justintimefordinner-lang, EthanA887,
  kasiraman, iamandi, matanatr96, Marshon, S P.
- Bad/suspicious domains: jonpa@local.dev, tfukaza@git.com,
  helengarcia84@web.forgetmenotstudio.org.uk.
- Corp domains: renuka.sagayaraj@gbritsolutions.com, suriya@bumblebeecreatives.com,
  henry@bestodds.com, ankush.sutar@cwdin.com, chris@cloudmagicgroup.com.
- Famous off-target: Kin Lane (apievangelist) — API evangelist, not options trader.

## Next cycle recommendations
- Re-mine `thetagang` bare-name search (p2+) + `theta gang` — richest retail pool.
- Rotate: `covered call`, `wheel strategy`, `cash secured put` (p2), `iron condor`
  (p2), `poor man's covered call` (p2) — page-2+ of these retail angles still open.
- Expect heavy dup; batch email `IN()` pre-dedup caught 15/42 (36% dup rate).
