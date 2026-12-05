# Cycle 62 — Fresh L1 candidates + flow-go/stacks-core continue (10 leads)

Date: Aug 19, 2026 (crypto-scout cron)
DB: 929 → 939 (10 net-new)

## Strategy

Two-track approach:
1. Opened SIX unmined L1/ecosystem candidates from the cycle60/61 next-cycle list: `dfinity/ic` (depth 50), `tezos/tezos` (50), `radixdlt/radixdlt-scrypto` (100), `hashgraph/hedera-services` (50), `casper-network/casper-node` (50), `onflow/cadence` (100).
2. Re-mined the two productive reservoirs at depth 200 (flow-go 181 raw, stacks-core 168 raw) and picked additional named candidates.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Emmanuel | Ferdman | emmanuelferdman@gmail.com | casper-node | crypto,casper,developer | 238242275 |
| Jakub | Zajkowski | ja.zajko@gmail.com | casper-node | crypto,casper,developer | 238242276 |
| Michał | Papierski | michal@papierski.net | casper-node | crypto,casper,developer | 238242277 |
| Brian | Doyle | briandoyle81@gmail.com | cadence | crypto,flow,developer | 238242278 |
| Jordan | Ribbink | jribbink@telus.net | cadence | crypto,flow,developer | 238242279 |
| Raymond | Zhang | zhangraymond05@gmail.com | cadence | crypto,flow,developer | 238242280 |
| Patrick | Fuchs | email@patrick-fuchs.com | cadence | crypto,flow,developer | 238242281 |
| Don | Park | don.park@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 238242282 |
| Adedayo | Akinpelu | adedayookinpelu@gmail.com | flow-go | crypto,flow,developer | 238242283 |
| Andrii | Diachuk | andriy.dyachuk95@gmail.com | flow-go | crypto,flow,developer | 238242284 |

## Fresh L1 candidate verdicts

- `casper-network/casper-node` — ⭐ productive (3 leads). Mostly @casper.network corporate but 3 clean personal emails surfaced. ~1 remaining.
- `onflow/cadence` — ⭐ productive (4 leads). Flow smart-contract language. Overlaps flow-go contributors. ~1-2 remaining (Bastian Müller@turbolent, Janez Podhostnik@ourplace.is — Janez already in DB under gmail, skip).
- `radixdlt/radixdlt-scrypto` — mostly @rdx.works corporate. 1 viable (Yulong Wu @outlook personal variant). Low priority.
- `hashgraph/hedera-services` — mostly @swirldslabs.com/@limechain.tech/@hashgraph.com corporate. 1 viable (Jendrik Johannes @onepiece.software). Low priority.
- `dfinity/ic` — ❌ corporate-only (@dfinity.org + noreply handles). Zero personal emails at depth 50.
- `tezos/tezos` — ❌ only 2 authors at depth 50 (both corporate/noreply). Skip.

## Reservoir Status

- `onflow/flow-go` depth 200 — ⭐ still the top reservoir. ~25+ named personal-email candidates remain: Amlandeep Bhadra, Andrew Meyer, Andrii Slisarchuk, Ardit Marku, Bjarte S. Karlsen, Daniel Holmes, Deniz Mert Edincik, Eng Zer Jun, Illia Malachyn, Josh Hannan, Khalil Claybon, Leon Yu, Martin Arrivets, Martin Gallagher, Nozim Mehrubonov, Ocean Cheung, Peter Siemens, Royston Tauro, Simon Hardy-Francis, Simon Zhu, Uliana Andrukhiv, William Dias, Yago Perez, Alexey Ivanov (savetherbtz@gmail.com), etc.
- `stacks-network/stacks-core` depth 200 — ~18+ remain: Adriano Di Luzio, Alejandro Criado-Pérez, Arturs Kirtovskis, Brady Ouren, Cyle Witruk, Francesco Leacche, Jacinta Ferrant, Jeff Bencin, Jesus Najera, Joey Yandle, Mårten Blankfors, Nikos Baxevanis, Parikalp Bhardwaj, Pavitthra Pandurangan, Rafael Cardenas, Scott Wild, Stjepan Golemac, Vadim Anufriev, Yuanhai He, Ikko Eltociear Ashimine, etc.

## Notes

- Both flow-go and stacks-core clones clean (no auth walls). No new auth-gated repos this cycle.
- Corporate-email filtering expanded: added dfinity.org, rdx.works, radixpublishing.com, casper.network, casperlabs.io, swirldslabs.com, limechain.tech, hashgraph.com, dapperlabs.com, blockstack.com, stacks.org, bitcoinl2labs.com, quiknode.io, make.services, tezos.com to the blocklist. Personal custom domains (papierski.net, turbolent.com, patrick-fuchs.com, criadoperez.com, rafaelcr.com, donp.org) kept — they are individual-dev self-hosted domains, high signal.
- CTE `INSERT ... RETURNING id` + secondary `INSERT INTO emails SELECT id FROM new_people` pattern — 10/10 clean, fully atomic, no name-lookup (avoids the 202M-row name-match anti-pattern).
- Name-collision pre-check on 18 shortlist names returned zero matches before insert.

## Next-cycle repos

- **flow-go depth 200/300** — continue mining ~25 remaining named candidates (highest priority).
- **stacks-core depth 200** — ~18 remaining.
- **radixdlt-scrypto depth 200** — deepen, Yulong Wu @outlook + maybe more personal emails below the corporate surface.
- **hashgraph depth 100** — Jendrik Johannes + deepen for more personal emails.
- **dfinity/ic, tezos/tezos** — mark corporate-only/saturated, skip.
