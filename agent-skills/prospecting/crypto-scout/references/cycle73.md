# Cycle 73 — aptos-core heavy bias + celestia/hedera/sei top-off, 10 leads

Date: Aug 22, 2026 (crypto-scout cron)
DB: 1041 → 1051 (10 net-new)

## Strategy

No re-clone — reused cycle71 full-history clones + author dumps
(`/tmp/cyc71_aptos-core_authors.txt`, `/tmp/cyc71_sei-chain_authors.txt`, plus cyc67 dumps for
hedera/celestia/flow/stacks). Regenerated dedup dumps from live DB — **switched cs_emails.txt to
ALL people.emails (2.48M rows, every source), not just crypto-scout.** This makes the filter's
primary `email in emails` check cross-source-aware, so cross-source dupes (e.g. dtolnay@gmail.com
under ai-scout) are now caught at filter time rather than needing a manual point-lookup pass.
Ran `/tmp/cs_filter2.py` (130 fresh: 11 sei + 119 aptos) and `/tmp/cs_filter.py` (57 fresh across
4 existing reservoirs). Biased 7/10 toward aptos-core (largest fresh pool), 3/10 spread across
celestia-app / hedera-services / sei-chain.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Xun | Li | lxfind@gmail.com | aptos-core | crypto,aptos,move,developer | 249777274 |
| Brian | Gesiak | modocache@gmail.com | aptos-core | crypto,aptos,move,developer | 249777275 |
| Andrei | Tonkikh | andrei.tonkikh@gmail.com | aptos-core | crypto,aptos,move,developer | 249777276 |
| Mika | Honkasalo | mika.honkasalo@gmail.com | aptos-core | crypto,aptos,move,developer | 249777277 |
| Antonio | Savage | afmsavage@gmail.com | aptos-core | crypto,aptos,move,developer | 249777278 |
| Sasha | Spiegelman | sasha.spiegelman@gmail.com | aptos-core | crypto,aptos,move,developer | 249777279 |
| Jake | Silverman | jakerosssilverman@gmail.com | aptos-core | crypto,aptos,move,developer | 249777280 |
| Biswarghya | Biswas | iambiswarghya@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 249777281 |
| Kristiyan | Selveliev | kselveliev@gmail.com | hedera-services | crypto,hedera,developer | 249777282 |
| Miika | Turkia | miika.turkia@gmail.com | sei-chain | crypto,sei,cosmos,developer | 249777283 |

⭐ Notable: Xun Li (lxfind@gmail.com — Aptos/Mysten Move core engineer, high-value protocol
figure), Brian Gesiak (modocache — well-known Rust/LLVM open-source contributor).

## Reservoir Status (post-cycle)

- `aptos-labs/aptos-core` — 119 fresh → 7 picked. ~112 clean personal remain (STILL the largest
  pool). Continue mining heavily.
- `sei-protocol/sei-chain` — 11 fresh → 1 picked. ~10 remain.
- `celestiaorg/celestia-app` — 21 fresh → 1 picked. ~20 remain (now richest existing reservoir).
- `hashgraph/hedera-services` — 15 fresh → 1 picked. ~14 remain.
- `onflow/flow-go` — 12 fresh → 0 picked. 12 remain (untouched this cycle).
- `stacks-network/stacks-core` — 9 fresh → 0 picked. 9 remain (thinning).

## Mismatch/throwaway flags (skip next cycle)

- **aptos-core pseudonyms (manual-exclude, confirmed recurring):** Metajack Libra
  (metajack+bors-libra@gmail.com), Davidwong Crypto (davidwong.crypto@gmail.com), Monte Carlo
  (tyeenoprom@gmail.com), Spectrum Lumiere (spectrum.lumiere@gmail.com), Sora Akatsuki
  (sora.akatsuki@gmail.com), Freezy Gem (freezy.gem0918@outlook.com).
- **aptos-core dups (pick one only):** Junha Park (0xjunha@gmail.com + vjunhav@gmail.com),
  Xudong Wang (xudon9 + xukiro@outlook.com).
- **Cross-repo dup:** Matthieu Vachon (matthieu.o.vachon@gmail.com) + Blas Irizar
  (rodrigblas@gmail.com) both appear in sei-chain AND aptos-core AND (Blas) celestia-app — pick
  from one repo only.
- **aptos-core non-ASCII names (skip or normalize):** Ha Đang, Thiên Toán, Álvaro Igualada,
  Víctor González, Philipp Gillé.
- **celestia-app suspicious:** "Alex Pikme" (waysanya1@gmail.com — "pick me" joke), "Lorsmirq
  Benton", "James Niken" (danylonepritvoreniy@gmail.com), "Otc Group" (coalbocman632), "Darryl
  Pau" (animeherox44). Plus the Kendra Sevilla (smpkdrew) / Afounso Souza (drewsmpk) near-dup
  pair and "Abu Khan" (really Abu Sayeed Khan — sayeedkhannabil@gmail.com).
- **hedera-services flagged:** Chinmay Chaudhari (sarvasvachaudhari55555@gmail.com), Tung Leo
  (tung.bquang@gmail.com, also "Tung Bui"), Ray Juang (rayver+github@gmail.com — plus-address).
- **flow-go flagged:** Fangyu Gai (greferry@gmail.com, also "Cirrus Gai"), Francois Dapper.
- **stacks-core flagged:** Ken Liao (yukanliao@gmail.com), Matteo Almanza (matteojug@gmail.com),
  Scott Wild (scott.mcclellan@gmail.com — name/email mismatch).

## Notes

- **Cross-source dedup upgrade:** dumping ALL people.emails (2.48M rows) into cs_emails.txt makes
  the filter's `email in emails` primary check cross-source-aware. This is strictly safer than the
  old crypto-scout-only dump and removes the manual point-lookup step for cross-source collisions
  (still retained as a belt-and-suspenders verification of the final 10 picks, which all came back
  empty). Memory cost is fine on K11 (90GB RAM; ~500MB set). ADOPT THIS PERMANENTLY.
- CTE `WITH p AS (INSERT ... RETURNING id) INSERT ... FROM p ON CONFLICT DO NOTHING` pattern:
  10/10 clean, contiguous ids (249777274–249777283). Confirmed reusable (5th consecutive cycle).
- All 10 final picks point-lookuped against ALL people.emails → zero collisions.

## Next-cycle repos (cycle74)

1. **aptos-labs/aptos-core** — ⭐ ~112 clean remain (largest pool). Bias here HEAVILY.
2. **celestiaorg/celestia-app** — ~20 remain (richest existing reservoir).
3. **hashgraph/hedera-services** — ~14 remain.
4. **onflow/flow-go** — 12 remain (untouched this cycle — mine next).
5. **sei-protocol/sei-chain** — ~10 remain.
6. **stacks-network/stacks-core** — 9 remain (thinning — consider retire or deepen).
