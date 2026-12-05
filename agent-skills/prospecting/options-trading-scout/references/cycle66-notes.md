# Cycle 66 (Aug 22, 2026) — Fresh GitHub search

**Result: 12 net-new** (DB 1328 → 1340, emails 1304 → 1316).

## Angles searched (10, all productive)
`exotic option pricing`, `local volatility model`, `swaption pricing`, `rough volatility`,
`hull white model`, `vasicek model`, `short rate model`, `covered call strategy`,
`options wheel strategy`, `black scholes python`.

→ 112 unique repos → 76 raw candidates → 60 curated (post-filter) → 12 inserted,
31 clean reserves saved to `/tmp/cycle66_netnew_reserves.json`.

## Inserted (12)
| First | Last | Email |
|-------|------|-------|
| Redwan | Mekrami | redwan.mekrami@yahoo.fr |
| Marc | Sabaté | marcsv87@gmail.com |
| Justin | Yu | 732jhy@gmail.com |
| Tianshu | Zhang | chaselzhang1222@foxmail.com |
| Rukmal | Weerawarana | rukmal.weerawarana@gmail.com |
| Bernhard | Hientzsch | hientzschb@gmail.com |
| Jincheng | Gong | jincheng.gong@hotmail.com |
| Gautier | Pellerin | gautier.pellerin@gmail.com |
| Koni | Marti | koni.marti@gmail.com |
| Bowei | Kang | kangbw702@gmail.com |
| Wenqi | Wu | wuwenqi_7@163.com |
| Eko | Widianto | ekowidianto@outlook.com |

## New garbage filters (add to SKILL.md pitfall list)
1. **`localhost.localdomain` / `.internal` / `.local` machine-hostname emails** — `orcan@localhost.localdomain`,
   `kangbowei@...yale.internal`. These are git misconfigs, not real contactable emails. Skip.
2. **No-`@` "email" fields** — some repos have malformed git authors where the email field is actually
   a second name (e.g. `евгений носов`, `pew pew pew`). Require `@` + valid TLD in the email before parsing.
3. **Domain-token surnames** — `andre.callme@gmail.com`→"Andre Callme", `pasha@capital.ai`→"Pasha Capital",
   `kelvin@kelvincapital.ai`→"Kelvin Capital", `agent@sigvol.io`→"Sigvol Agent", `mordorgong@foxmail.com`→"Mordor Gong".
   Extend BAD_SURNAMES with `callme`, `capital`, `agent`, `mordor`, `sigvol`.

## Famous-quant dups already in DB (caught by email IN())
Jim Gatheral, Matthew Dixon, Davis Edwards, Simon Turkel, Claudio Rinella(?), Matthew Dixon —
all returned by the search but their emails were already present (prior cycles + other scouts).

## Cycle 67 recommendation
Drain `/tmp/cycle66_netnew_reserves.json` (31 clean) with zero clone cost via
`scripts/drain_netnew_reserves.py`, then fresh-search: `exotic option pricing` p3+,
`local volatility` p2+, `swaption` p2+, `rough volatility` p2, `hull white` p3, `vasicek` p3.
Keep the new filters above.
