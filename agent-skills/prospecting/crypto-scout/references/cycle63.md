# Cycle 63 — Full-history sweep (blob:none) of flow-go/stacks + radix/hedera first mine (12 leads)

Date: Aug 19, 2026 (crypto-scout cron, second run of day)
DB: 939 → 951 (12 net-new)

## Strategy

Used the `--filter=blob:none --no-checkout` FULL-history clone technique (surfaces every committer, not just top-N) on four repos:
- `onflow/flow-go` → 249 authors (vs 181 at depth 200)
- `stacks-network/stacks-core` → 281 authors (vs 168 at depth 200)
- `radixdlt/radixdlt-scrypto` → 101 authors (first full mine — cycle62 only peeked)
- `hashgraph/hedera-services` → 293 authors (first full mine — cycle62 only peeked)

190 total candidates after filters; 12 inserted (balanced across all four fresh reservoirs).

## Inserted (12 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Alexander | Cyon | alex.cyon@gmail.com | radix-scrypto | crypto,radix,developer | 238330341 |
| Joshua | Primero | jprimero@gmail.com | radix-scrypto | crypto,radix,developer | 238330342 |
| Sergiy | Yevtushenko | sergiy.yevtushenko@gmail.com | radix-scrypto | crypto,radix,developer | 238330343 |
| Yulong | Wu | yulongwu@outlook.com | radix-scrypto | crypto,radix,developer | 238330344 |
| Ivan | Kavaldzhiev | ivankavaldzhiev@gmail.com | hedera-services | crypto,hedera,developer | 238330345 |
| Jendrik | Johannes | jendrik.johannes@gmail.com | hedera-services | crypto,hedera,developer | 238330346 |
| Georgi | Yazovaliyski | georgi.yazovaliiski@gmail.com | hedera-services | crypto,hedera,developer | 238330347 |
| Dimitar | Dinev | mitkojc@gmail.com | hedera-services | crypto,hedera,developer | 238330348 |
| Amlandeep | Bhadra | amlandeep1912@gmail.com | flow-go | crypto,flow,developer | 238330349 |
| Martin | Arrivets | arrivets@gmail.com | flow-go | crypto,flow,developer | 238330350 |
| Simon | Hardy-Francis | simonhf@gmail.com | flow-go | crypto,flow,developer | 238330351 |
| Jacinta | Ferrant | jacinta.ferrant@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 238330352 |

## Reservoir Status (post-cycle)

- `radixdlt/radixdlt-scrypto` — ⭐ FRESH RESERVOIR, now productive. Founders Alexander Cyon + Joshua Primero captured this cycle. Remaining personal gmail: Michal Zajda (zajdamichal@gmail.com), Diego Santos (diegomrsantos@gmail.com), Peter Kim (unghuuduc@gmail.com — email/name mismatch, verify before insert), Florian Pieper (@pieper.ai custom), Robert Horvath (@nyar.eu custom). ~4-6 remaining.
- `hashgraph/hedera-services` — ⭐ FRESH RESERVOIR, large (293 authors, ~25 personal gmail surfaced). Remaining personal gmail: Georgi Georgiev, Georgi Lazarov, Daniel Ivanov, Bilyana Gospodinova, Nikolay Atanasow, Konstantina Blazhukova, Kristiyan Selveliev, Lazar Petrovic, Stefan Stefanov, Suvrat Acharya, Vasil Boyadzhiev, Yoan Sredkov, Zhivko Petkov, Vinicius Souza, Tung Leo, Hamza Elzarw, Harsh Sawarkar, Samson Goddy, Kim Rader, Tanner Ferguson, Diogo Pereira, Chinmay Chaudhari, Albert Tam, Ivan Ivanov, Ray Juang, etc. ~20+ remaining.
- `onflow/flow-go` — full sweep surfaced ~28 personal gmail candidates (depth 200 only got a fraction). Remaining personal gmail after this cycle: Andrew Meyer, Andrii Slisarchuk, Ardit Marku (markoupetr@gmail.com — name/email mismatch, verify), Daniel Holmes, Josh Hannan, Khalil Claybon, Leon Yu, Nozim Mehrubonov, Ocean Cheung, Peter Siemens, Royston Tauro, Simon Zhu, Uliana Andrukhiv, William Dias, Yago Perez, Benjamin Meter (icloud), Diego Aranha, Fangyu Gai, Lokesh Kohli, Illia Malachyn, Taras Maliarchuk, etc. ~20+ remaining.
- `stacks-network/stacks-core` — full sweep 281 authors, ~20 personal gmail remaining: Arturs Kirtovskis, Brady Ouren (tippenein@gmail.com), Francesco Leacche, Jeff Bencin, Jesus Najera, Nikos Baxevanis, Pavitthra Pandurangan, Reed Rosenbluth, Stjepan Golemac, Dan Trevino, Matteo Almanza (matteojug@gmail.com), Cyle Witruk (outlook), Guy Lepage, etc.

## Corporate-domain blocklist additions (cycle63)

Add to CORP_DOMAINS: `swirlds.com` (Swirlds Labs — distinct from swirldslabs.com), `flowfoundation.org`, `flowfoundation.com`, `axiomzen.co` (Axiom Zen), `stackslabs.com` (Stacks Labs/Hiro), `trustmachines.co` (Trust Machines), `onename.com` (Blockstack), `algorand.com` (Algorand Inc). Also note `dapperlabs.com` already blocklisted. Many contributors have BOTH corporate + personal gmail — always prefer the gmail.

## Notes

- `--filter=blob:none --no-checkout` full-history clone is now the DEFAULT for these L1 repos — it surfaces 40-60% more authors than depth 200 and completes in ~15-30s (blobs not fetched). No auth walls hit.
- Name/email mismatch flags to verify before future insert: Ardit Marku (markoupetr@gmail.com — looks like "Petr Markou"), Tom Haile (bradford.haile@gmail.com — likely "Bradford Haile"), Scott Wild (scott.mcclellan@gmail.com), Fangyu Gai (greferry@gmail.com), Peter Kim (unghuuduc@gmail.com). Skip unless verified.
- "Eng Zer Jun" (engzerjun@gmail.com) in flow-go — parse split to "Eng Jun"; real name is "Eng Zer Jun" (3 tokens). Handle 3+ token names carefully (first="Eng", last="Jun" loses "Zer").
- CTE `INSERT ... RETURNING id, primary_email` → secondary `INSERT INTO emails SELECT id, primary_email` pattern — 12/12 clean, atomic.

## Next-cycle repos (cycle64)

- **hedera-services** — continue mining ~20+ personal gmail (highest remaining volume).
- **flow-go** — continue ~20+ personal gmail.
- **stacks-core** — continue ~20 personal gmail.
- **radix-scrypto** — finish small remaining pool (Michal Zajda, Diego Santos).
- Consider NEW unmined L1 candidates if want fresh surface: `dfinity/ic` (corporate-only, skip), `celestiaorg/celestia-app`, `babylonlabs-io/babylon`, `near/nearcore` (mined cycle31), `aptos-labs/aptos-core` (mined cycle19), `mystenlabs/sui` (corporate-heavy).
