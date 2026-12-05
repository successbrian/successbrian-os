# Cycle 71 — Fresh L1 opening (sei-chain + aptos-core), 10 leads

Date: Aug 21, 2026 (crypto-scout cron)
DB: 1021 → 1031 (10 net-new)

## Strategy

Opened TWO fresh L1 ecosystems via full-history clone (`--filter=blob:none --no-checkout`):
`sei-protocol/sei-chain` (132 authors) and `aptos-labs/aptos-core` (883 authors — Diem/Libra lineage).
Regenerated dedup dumps from live DB (1049 emails, 1021 names). Ran `/tmp/cs_filter.py` on the
4 existing reservoirs (61 fresh) and new `/tmp/cs_filter2.py` on the 2 fresh L1 repos (158 fresh).
Biased heavily toward fresh L1 (10 of 10 picks) to avoid saturating the thinning existing pools.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Assaf | Morami | assaf.morami@gmail.com | sei-chain | crypto,sei,cosmos,developer | 245871402 |
| Brandon | Weng | wengbrandon@gmail.com | sei-chain | crypto,sei,cosmos,developer | 245871403 |
| Cody | Wang | codywang999@gmail.com | sei-chain | crypto,sei,cosmos,developer | 245871404 |
| Kartik | Bhat | kartikbhatri@gmail.com | sei-chain | crypto,sei,cosmos,developer | 245871405 |
| Shab | Dao | dirtyshab@protonmail.com | sei-chain | crypto,sei,cosmos,developer | 245871406 |
| Uday | Patil | udpatil@gmail.com | sei-chain | crypto,sei,cosmos,developer | 245871407 |
| Sam | Blackshear | sam.blackshear@gmail.com | aptos-core | crypto,aptos,move,developer | 245871408 |
| Wolfgang | Grieskamp | wgrieskamp@gmail.com | aptos-core | crypto,aptos,move,developer | 245871409 |
| Alin | Tomescu | tomescu.alin@gmail.com | aptos-core | crypto,aptos,move,developer | 245871410 |
| Victor | Shyba | victor.shyba@gmail.com | aptos-core | crypto,aptos,move,developer | 245871411 |

⭐ Notable picks: Sam Blackshear (Move co-creator, Mysten/Sui co-founder), Wolfgang Grieskamp
(Move language designer, Aptos), Alin Tomescu (Aptos cryptographer). High-value protocol figures.

## Reservoir Status (post-cycle)

- `aptos-labs/aptos-core` — 137 fresh → 4 picked. ⭐ LARGEST FRESH POOL EVER (~130 clean personal
  emails remain: gmail/outlook/protonmail). Corporate blocklist added: aptoslabs.com, calibra.com,
  diem.com, fb.com, meta.com, bytedance.com. Mine aggressively next 5+ cycles.
- `sei-protocol/sei-chain` — 21 fresh → 6 picked. ~15 clean remain (Dylan Schultz, Jeremy Wei,
  Eric Karlsson, Matthieu Vachon, Omar Garcia, Miika Turkia, etc.). Corporate: seinetwork.io.
- Existing reservoirs (from cycle67 dumps, still valid):
  - `hashgraph/hedera-services` — ~13 clean remain (richest existing pool).
  - `celestiaorg/celestia-app` — ~8 clean remain.
  - `onflow/flow-go` — ~7 clean remain.
  - `stacks-network/stacks-core` — ~6 clean remain (thinning, consider retire).

## Mismatch/throwaway flags (skip next cycle)

- **Ikko Ashimine (eltociear@gmail.com)** — appears in sei-chain dump too now (stacks + hedera +
  sei). Mass GitHub typo-fixer. Skip permanently.
- aptos-core pseudonyms: "Metajack Libra" (bors handle), "Davidwong Crypto", "Monte Carlo"
  (tyeenoprom), "Spectrum Lumiere", "Sora Akatsuki" (anime), "Freezy Gem". Manual-exclude.
- aptos-core dup: "Junha Park" has two emails (0xjunha@gmail.com + vjunhav@gmail.com) — pick one.
- aptos-core non-ASCII: "Ha Đang", "Thiên Toán", "Álvaro Igualada", "Víctor González" — normalize
  accents before insert (or skip non-ASCII).

## Notes

- CTE `WITH p AS (INSERT ... RETURNING id) INSERT ... FROM p ON CONFLICT DO NOTHING` pattern:
  10/10 clean, contiguous ids (245871402–245871411). Confirmed reusable (3rd consecutive cycle).
- `git clone --filter=blob:none --no-checkout` works clean for both fresh L1s (~60-90s each).
  aptos-core is large (883 authors) — worth full-history every time.
- Cross-source email point-lookup returned empty for all 10 picks before insert (no collisions).

## Next-cycle repos (cycle72)

1. **aptos-labs/aptos-core** — ⭐ ~130 clean remain (largest pool). Bias here HEAVILY.
2. **sei-protocol/sei-chain** — ~15 clean remain.
3. **hashgraph/hedera-services** — ~13 clean remain.
4. **celestiaorg/celestia-app** — ~8 clean remain.
5. **onflow/flow-go** — ~7 clean remain.
6. **stacks-network/stacks-core** — ~6 clean remain (thinning — retire or deepen).
