# Forex Scout — Session 2026-08-14 Tier 50 (cron #3, ~21:23 UTC)

**Result: 5 new prospects (IDs 237125954–237125958).** Total cataloged repos now ~324+; total prospects ~395+.

## Key Finding — Prior run ~1h ahead

A prior forex-scout run (~15:15 CDT / 20:15 UTC, IDs 237103183+) already swept today's repos up to ~20:15 UTC. 7/9 of my first-batch candidates were ALREADY in DB (Mahdi Masoumian, Sany Adika Prayata, Tshepo Bontiya, Gedeon Compaore, Benedict Orji, Nouran Alsharawneh, Alex Okoji).

**Fresh yield came ONLY from:**
1. Repos created 20:00–20:40 UTC (the ~1h post-run window): Kenneth LeGare (20:40), Brian Sullivan (20:18), Soroush Darwish (20:00), Beatrice Nderitu (20:06).
2. Stragglers the prior run missed: Cayl Binarao's SMCWEBPAGE (created 07:15 UTC, surfaced only under `smc` term).

**Actionable rule:** When a large fraction of candidates dedup-hit, the prior run is ~1h ahead. Filter candidates by `created_at >= ~20:15 UTC` (or `>= now - 90min`) BEFORE cloning, and pivot to untried terms. Do NOT re-mine the same window.

## Prospects (new, not in DB)

| Repo | Prospect | Email | Name source |
|------|----------|-------|-------------|
| DataHiveMind/Deep-Reinforcement-Learning-for-Optimal-Hedging-under-Market-Frictions | Kenneth LeGare | kennethlegare5@gmail.com | git author name |
| highlows-ai/h8-liquidity-cockpit | Brian Sullivan | briansullivan1226@gmail.com | git author name |
| beatricenderitu813-boop/bwtraders-backend | Beatrice Nderitu | beatricenderitu813@gmail.com | handle+email ("beatricenderitu") |
| cayljosephsilveriobinarao-max/SMCWEBPAGE | Cayl Binarao | cayljosephsilverio.binarao@my.smciligan.edu.ph | handle+email full name |
| SouroushD/Falcon | Soroush Darwish | srwshydrwysh@gmail.com | Persian vowel-less transliteration |

## Productive terms this cycle

- `hedging` → DataHiveMind (Kenneth LeGare), gxctq56/Deep_Hedging_Onboarding (no-name)
- `forex-trading` → SouroushD/Falcon, bensonsparks7 (dup), sparlit (no-name)
- `price-action` → Twispra/al-brooks (noreply), rezaghasemi800 (empty)
- `xau` → Craig-Pang/QuantXAU (noreply, name only), xudayberdiyev (dup), tfqhd (empty), liyueheng (codex bot)
- `smc` → Cayl Binarao (new), TraderFaisal (dup), shopanbuy (no-name)

## New name patterns

- **Persian vowel-less transliteration:** `srwshydrwysh@gmail.com` + handle `SouroushD` → "Soroush Darwish" (سروش درویش). The "D" in the handle = initial of surname confirmed by email local-part.
- **Uzbek surname-first:** `xudayberdiyevsohibjon` → "Sohibjon Xudayberdiyev" (already in DB from prior run).
- **Academic emails:** `@is.ocha.ac.jp` / `@my.smciligan.edu.ph` are real but often student-ID local-parts. Cayl Binarao's full name appeared in BOTH the handle AND the email local-part → trustworthy. `g2320544@is.ocha.ac.jp` (YukaYuu) = student ID, no name → skip.

## Dry holes

- `ict` term = ~100% school homework (Fairview ICT10 Q1 Seatwork — dozens of student repos). Filter entirely.
- `gold` term = jewelry/games/wedding/motorcycle noise (MarkusJostock/GoldwingRadar = Honda motorcycle radar).
- Handle-only noreply with no bio email: Craig-Pang, Twispra (profile name "twispark"), IfStats, yole-shop-oficial ("YOLE SHOP" brand).
- Name/email mismatch: dmitryv723 (sscvg8@gmail.com), RayRawat (meekaer@gmail.com).
- `.local` git emails (unreachable): Charles Rosal (sculptedbychrist), Hung Nguyen (hungnt46).
- Empty clones (0 authors): SMC-OS/smc-pro-studio, foujdaars/priyank_sagar_30, tfqhd/xau-sentinel, rezaghasemi800, amirpapi13931393.
- OpenAI Codex bot commits: foujdars/priyank_sagar_30, liyueheng340/leeer.

## DB notes

- `people.people.id` has `DEFAULT nextval('people.people_id_seq')` confirmed — simple INSERT (no explicit id) works.
- Batch DO block with email-based dedup (`IF EXISTS (SELECT 1 FROM people.emails WHERE lower(email)=lower(...))`) worked cleanly; populated `primary_email` + `extra_data` jsonb (repo).
