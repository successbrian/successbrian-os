# Forex Scout — Tier 83 (Aug 25, 2026 cron #6, ~21:00 UTC)

Sixth run Aug 25. **Result: 15 net-new prospects (IDs 267616228–267616242), 4 dupes.**

## Strategy — clean RANGE query for the Jul 11–31 gap

Tier 82 mined Jul 2–10; this run mined the **Jul 11–31 gap** via `created:2026-07-11..2026-07-31`.
10 terms (mql5/metatrader/scalper/smc/xau/gold/xauusd/mt5/forex/candlestick) → 925 unique repos
→ relevance+noise filter (name/desc tokens; drop mT5-NLP, jewelry/gold-*, smc-school-homework,
router/keyboard/game noise) → 846 candidates → owner-dedup + score-rank → cloned top 80 →
59 commit emails → **15 net-new** after email-dedup.

## Inserted (15) — name patterns

- **Hungarian:** Sandor Toth (git "Sanyi Toth" nickname, email `sandor.toth@` authoritative)
- **Japanese:** Hiroaki Miyata (email `miyatahiroaki0809` surname-first → first Hiroaki last Miyata)
- **German personal-domain:** Nils Lerche (`nbl@nilslerche.de`)
- **Sri Lankan:** Upul Senarath was a DUP (already in DB); kept out
- **Kenyan:** Bryan Kiptoo (`kiptoo.bryan` surname-first → first Bryan last Kiptoo), Yan Kilu
- **South African:** Thapelo Baloyi (`baloyithapelo30` surname-first → first Thapelo last Baloyi)
- **Indonesian:** Herman Riadi, Nugroho Pratama (`nugrohoadhipratama` → drop middle Adhi), Jayden Kurniawan
- **Iranian:** Farhad Shahsavan (`farhad.shahsavan`), Leyla Khojasteh (`n.khojasteh80`)
- **Indian:** Bipin Vishwakarma, Mudith Mokshan, Kiran Patel (DUP), Jayadev Rana (DUP), Nazeer Shaik (`shaiknazeer2403`)
- **Cameroonian:** Paul Fokoua was a DUP (git "Fokoua Paul Emmanuel" → first Paul last Fokoua)

## Dupes (4, already in DB from siblings)

Kiran Patel (kiranpatel.it@gmail.com), Upul Senarath (upulsenarath49115@gmail.com),
Jayadev Rana (bluealgocapital@gmail.com), Paul Fokoua (chipseremmanuel@gmail.com).

## Farm confirmed

`ischhfd83@rambler.ru` sockpuppet farm STILL active in Jul 11–31 window — 6 handles share it:
NulveKN, ZovraT, amir110 (ZovraT committed), ZrakD, VelmoPk, Avenmoqe (all MT5/volume-profile
indicator repos). Email-filtered out on sight (already in bare-term map).

## Next-run guidance

- **Jul 2–31 historical gap is now FULLY mined** (Tier 82 = Jul 2–10, Tier 83 = Jul 11–31).
- Next untapped slice: **Jun 2026** via `created:2026-06-01..2026-06-30` (older, lower yield but
  genuinely unmined), OR rotate fresh terms on the already-covered Jul window.
- Fresh today window still mined by siblings — do NOT re-run `created:>2026-08-24` canonical.
- Ranking works well: owner-dedup + score on name-tokens (forex/xau/mt5/mql5/ea/scalp=+2 each,
  desc "expert advisor"/"metatrader"/"xauusd"=+1, crypto/stock desc −2) surfaced the cleanest
  clones first. Cloning top 80 (not all 846) was enough for 15 net-new.
