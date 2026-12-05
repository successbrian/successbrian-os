# Cycle 74 — aptos-core heavy bias + celestia/hedera/flow top-off, 10 leads

Date: Aug 22, 2026 (crypto-scout cron)
DB: 1051 → 1061 (10 net-new)

## Strategy

No re-clone — reused cycle71 full-history clones + author dumps
(`/tmp/cyc71_aptos-core_authors.txt`, `/tmp/cyc71_sei-chain_authors.txt`, plus cyc67 dumps for
hedera/celestia/flow/stacks). **Regenerated BOTH dedup dumps from live DB first** (cs_emails.txt =
ALL people.emails 2.49M rows; cs_names.txt = 1051 crypto-scout names) — the on-disk dumps were from
cycle73's pre-insertion state and would otherwise re-find cycle73's 10 leads. Ran `/tmp/cs_filter2.py`
(122 fresh: 10 sei + 112 aptos) and `/tmp/cs_filter.py` (55 fresh across 4 existing reservoirs).
Biased 7/10 toward aptos-core (largest pool), 1 celestia + 1 hedera + 1 flow.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Junkil | Park | juki14@gmail.com | aptos-core | crypto,aptos,move,developer | 250729163 |
| Nikhil | Gupta | nikhilgupta.iitk@gmail.com | aptos-core | crypto,aptos,move,developer | 250729164 |
| Patrick | Connolly | patrick.c.connolly@gmail.com | aptos-core | crypto,aptos,move,developer | 250729165 |
| Konstantin | Lukaschenko | k.lukaschenko@googlemail.com | aptos-core | crypto,aptos,move,developer | 250729166 |
| Yucong | Sun | sunyucong@gmail.com | aptos-core | crypto,aptos,move,developer | 250729167 |
| Aleksandre | Khokhiashvili | skhokhi@gmail.com | aptos-core | crypto,aptos,move,developer | 250729168 |
| Ivan | Morozov | morozovwin@gmail.com | aptos-core | crypto,aptos,move,developer | 250729169 |
| Vlad | Krinitsyn | krinitsinv@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 250729170 |
| Vasil | Boyadzhiev | vasil.boiadzhiev@gmail.com | hedera-services | crypto,hedera,developer | 250729171 |
| Benjamin | Meter | benjaminkvm@icloud.com | flow-go | crypto,flow,developer | 250729172 |

## Reservoir Status (post-cycle)

- `aptos-labs/aptos-core` — 112 fresh → 7 picked. ~105 clean remain (STILL the largest pool).
- `celestiaorg/celestia-app` — 20 fresh → 1 picked. ~19 remain (richest existing reservoir).
- `hashgraph/hedera-services` — 14 fresh → 1 picked. ~13 remain.
- `onflow/flow-go` — 12 fresh → 1 picked. ~11 remain.
- `sei-protocol/sei-chain` — 10 fresh → 0 picked. ~10 remain.
- `stacks-network/stacks-core` — 9 fresh → 0 picked. ~9 remain (thinning — consider retire/deepen).

## Mismatch/throwaway flags (skip next cycle)

- **Carry-forward cycle73 flags still active:** aptos pseudonyms (Metajack Libra
  metajack+bors-libra@gmail.com, Davidwong Crypto, Monte Carlo tyeenoprom, Spectrum Lumiere, Sora
  Akatsuki, Freezy Gem freezy.gem0918@outlook.com), Junha Park dup (0xjunha + vjunhav), Xudong Wang
  (xukiro@outlook.com + xudon9), cross-repo dups Matthieu Vachon (matthieu.o.vachon@gmail.com,
  sei+aptos) and Blas Irizar (rodrigblas@gmail.com, sei+aptos+celestia), non-ASCII names (Ha Đang,
  Thiên Toán, Álvaro Igualada alilloig, Víctor González helios.vmg, Philipp Gillé philipp.gille).
- **NEW aptos-core name-variant dup:** "Yuan Xy" (yuanxinyu.hangzhou@gmail.com) = "Yuan Yu"
  (yuan_xin_yu@hotmail.com) = same person "Yuan Xinyu" — pick ONE only.
- **NEW aptos-core name/email mismatch:** Nurullah Kuru (giraykuru@gmail.com — likely "Giray Kuru"),
  Filip Catalin (alexandrufilip23@yahoo.com), Irvin Opendive (irvsteve), Abdelkrim Brussels
  (aboujraf@hotmail.com), Ryan Lee (drdgvhbh@gmail.com — gibberish local-part).
- **flow-go mismatch:** Tom Haile (bradford.haile@gmail.com — likely "Bradford Haile").
- **celestia-app suspicious (carry-forward):** Alex Pikme, Lorsmirq Benton, James Niken, Otc Group,
  Darryl Pau, Kendra Sevilla/Afounso Souza near-dup pair, "Abu Khan" (really Abu Sayeed Khan).

## Notes

- CTE `WITH p AS (INSERT ... RETURNING id) INSERT ... FROM p ON CONFLICT DO NOTHING` pattern: 10/10
  clean, contiguous ids (250729163–250729172). 6th consecutive cycle.
- Regenerating cs_emails.txt + cs_names.txt from live DB BEFORE running filters is MANDATORY when
  reusing a prior cycle's on-disk dumps — otherwise you re-find the previous cycle's inserts.
- All 10 final picks point-lookuped against ALL people.emails → zero collisions.

## Next-cycle repos (cycle75)

1. **aptos-labs/aptos-core** — ⭐ ~105 clean remain (largest pool). Bias here HEAVILY.
2. **celestiaorg/celestia-app** — ~19 remain (richest existing reservoir).
3. **hashgraph/hedera-services** — ~13 remain.
4. **onflow/flow-go** — ~11 remain.
5. **sei-protocol/sei-chain** — ~10 remain.
6. **stacks-network/stacks-core** — ~9 remain (thinning).
