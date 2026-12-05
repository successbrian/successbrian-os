# Crypto Scout Archive — Cycle Logs (Aug 26–30, 2026)

This file archives the verbose per-cycle log entries that were formerly inline in SKILL.md. Kept here for historical reference; the live SKILL.md Recent Cycle Log section references this archive.

## Aug 30, 2026 — Targeted Fresh Repo Cycle (+10 leads, DB 1749→1759)
38 repos checked, 37 cloned (1 404: `galacticcouncil/galacticcouncil` — confirmed truly dead, not a redirect trap). 1,418 raw valid candidates → 775 after cross-source email dedup (2,504,192 existing emails loaded) → 492 after name collision check (283 already-in-DB devs caught: Pieter Wuille, Matt Corallo, Jameson Lopp, Vitalik, etc.) → 461 after intra-set name dedup → 10 selected (0 ProtonMail). All 10/10 verified via JOIN query. IDs 278367834–278367843. Top-yield repos: `bitcoinknots/bitcoin` (1,063 authors, 704 valid names — richest reservoir for 2nd consecutive cycle, depth-150 confirmed), `bnb-chain/bsc` (227/114), `hummingbot/hummingbot` (212/106), `Algorand/go-algoragon` (74/64). NFKD normalization confirmed on Paweł Pierścionek and Michał Zabielski. Parenthetical name parsing confirmed on Carlo Alberto Ferraris. Full stats in `references/aug30-targeted-cycle-1749-1759.md`.

## Aug 29, 2026 — Fresh Repo Expansion Cycle (+14 leads, DB 1646→1660)
14 leads from 9 unmined repos (hummingbot, stellar, near, askmike/gekko, balancer, pancakeswap, liquity, irnb, galacticcouncil). Social sources (Reddit, Medium, Substack, YouTube) all verified dead — only GitHub commit mining produces results.

## Aug 29 v2 Cycle (+10 leads, DB 1606→1616)
38 repos checked (12 public, 26 private/404), 12 cloned → 117 valid candidates → 62 after cross-source email dedup → 36 after name collision check (26 already in DB) → 31 after name-level dedup → 10 selected across zcash/aave/balancer/celo/synthetix/zen/celestia/near. 5 bugs found and fixed (variable swap, substring matching, ARRAY syntax, bot email filtering, name-level dedup). Solana ecosystem repos (jup-ag, raydium, orca, marinade, saber) all went private — pivot to L2 periphery confirmed.

## Aug 29 Expansion Cycle (+10 leads, DB 1532→1542)
8 repos cloned: gaia (101), lido-dao (62), scroll (25), starkgate (4), curve (8), evm-dafny (3), surya (7), aave-v3-core (18) → 228 raw → 94 filtered → 10 inserted. Top 10: Roee Gross, Dori Medini, Guy Velleman, Dan Brownstein (StarkWare @starkware.co), Haichen Shen, Sina Pilehchiha (@scroll.io), Andre Cronje (@yearn.finance), Yuri Tkachenko, George Avsetsin (@lido.fi), Sam Kozin.

## Aug 29 Targeted Cycle (+11 leads, DB 1708→1719) 
Ran crypto_scout_targeted_cycle.py. 22 repos cloned (5 skipped private/404). ~450 raw → 140 after email dedup → 116 after name collision → 112 after intra-set dedup → 11 inserted. Verified via JOIN.

## Older Cycles (Aug 97–102)
See individual reference files: cycle97.md through cycle102.md. Key reservoirs mined: bnb-chain/bsc (274 authors, ~140 clean remain), 0xProject/protocol (274 authors, ~60 remain), aptos-labs/aptos-core (883 authors, ~42 remain — mostly flagged pseudonyms). Bitcoin depth 300 yielded 150 clean from 469 candidates. Cosmos ecosystem (celestia-app, neutron, cosmwasm, hedera, flow, stacks) produced 60+ leads across cycles.

## Historical Reservoir Status
| Reservoir | Status (Aug 29) | Clean Remaining |
|-----------|----------------|-----------------||
| bnb-chain/bsc | ⚠️ SATURATED but still richest pool | ~120+ |
| 0xProject/protocol | Productive | ~45 |
| aptos-labs/aptos-core | SATURATED — mostly pseudonyms | ~42 |
| bitcoin/bitcoin (depth 300) | ⭐ FRESH reservoir | ~150 |
| bitcoinknots/bitcoin (depth 150) | ⭐ RICHEST single-repo yield (2nd consecutive cycle) | ~700+ |
| cosmos/gaia | Fresh | ~95+ |
| celestiaorg/celestia-app | Drained | 0 |
| sei-protocol/sei-chain | Productive | ~15 |
| zcash/zcash | Productive | ~50 |
