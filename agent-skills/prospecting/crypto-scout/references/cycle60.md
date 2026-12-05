# Cycle 60 — Fresh L1 ecosystem opening (Stacks / Cardano / Flow / Stellar, 10 leads)

Date: Aug 18, 2026 (crypto-scout cron)
DB: 909 → 919 (10 net-new)

## Strategy

Ergo/zcash pools drained at cycle59. Opened FOUR fresh L1 ecosystems never mined in 59 cycles:
- `stacks-network/stacks-core` (Bitcoin L2, Rust) — depth 100
- `stellar/stellar-core` (Stellar L1, C++) — depth 100
- `IntersectMBO/cardano-node` (Cardano, Haskell) — depth 50
- `onflow/flow-go` (Flow, Go) — depth 100

All four clones succeeded (no auth walls). Flow-go was the surprise goldmine (34 raw candidates). Stacks-core strong (18 raw). Cardano/stellar smaller surface pools.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Aaron | Blankstein | kantai@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 238012538 |
| Hank | Stoever | hstove@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 238012539 |
| Jude | Nelson | judecn@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 238012540 |
| Federico | De Felici | fdf8210@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 238012541 |
| Samuel | Leathers | disasm@gmail.com | cardano-node | crypto,cardano,developer | 238012542 |
| Hamish | Mackenzie | Hamish.K.Mackenzie@gmail.com | cardano-node | crypto,cardano,developer | 238012543 |
| Janez | Podhostnik | janez.podhostnik@gmail.com | flow-go | crypto,flow,developer | 238012544 |
| Jordan | Schalm | jordan.schalm@gmail.com | flow-go | crypto,flow,developer | 238012545 |
| Ali | Serag | mr.ali.serag.eldin@gmail.com | flow-go | crypto,flow,developer | 238012546 |
| Marta | Lohova | marta.lohova@gmail.com | stellar-core | crypto,stellar,developer | 238012547 |

## Reservoir Status (fresh, largely unmined)

- `onflow/flow-go` — ⭐ LARGE fresh reservoir. ~34 raw at depth 100, 3 mined. ~25+ named candidates remain (Andrii Slisarchuk, Ardit Marku, Daniel Holmes, Daniel Sainati, Illia Malachyn, Josh Hannan, Khalil Claybon, Leo Zhang, Nozim Mehrubonov, Ocean Cheung, Royston Tauro, Simon Zhu, Supun Setunga, Uliana Andrukhiv, Yurii Oleksyshyn, Amlandeep Bhadra, Andrew Meyer, Gregor G@pm.me, etc.). Deeper depth (200+) likely more.
- `stacks-network/stacks-core` — ⭐ FRESH. ~18 raw at depth 100, 4 mined (incl. 3 Blockstack/Stacks founders: Aaron Blankstein, Hank Stoever, Jude Nelson). ~12 remaining (Jacinta Ferrant, Jeff Bencin, Matthew Little zone117x, Nikos Baxevanis, Roberto De Ioris, Francesco Leacche, etc.). Depth 200+ worth trying.
- `IntersectMBO/cardano-node` — small surface pool (~6 raw at depth 50, 2 mined). Pablo Lamela, Karl Knutsson, Paolo Veronelli remain. Deeper depth likely more but Haskell corp-heavy.
- `stellar/stellar-core` — tiny surface pool (~2 raw at depth 50, 1 mined). tamirms handle unparseable. Depth 200+ recommended before calling saturated.

## Notes

- All 4 clones clean, zero auth walls — fresh L1 opening is the reliable pattern when a pool drains.
- `dan.jordon+stackslabs@gmail.com` (Daniel Jordon) already in DB — plus-address variant; skip. `dimitris.apostolou@icloud.com` already in DB (from aave cycles).
- Used cycle59's CTE `INSERT ... RETURNING id` pattern — 10/10 clean, atomic person+email.
- People.people id DEFAULT nextval confirmed working (no explicit nextval needed).

## Next-cycle repos

- **flow-go depth 200+** — finish the ~25 remaining named candidates (highest priority, proven yield).
- **stacks-core depth 200+** — ~12 remaining.
- **stellar-core depth 200+** — surface pool tiny, deepen before judging.
- **cardano-node depth 100+** — small but a couple more (Pablo Lamela, Karl Knutsson).
- **Fresh L1 candidates (unmined):** `dfinity/ic` (Internet Computer), `onflow/cadence`, `radixdlt/radixdlt-scrypto`, `casper-network/casper-node`, `hashgraph/hedera-services`, `tezos/tezos`.
