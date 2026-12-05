# Cycle 64 — hedera/flow/radix/stacks continue + celestia-app & babylon first mine (10 leads)

Date: Aug 19, 2026 (crypto-scout cron, third run of day)
DB: 951 → 961 (10 net-new)

## Strategy

`--filter=blob:none --no-checkout` full-history sweep of the four active reservoirs
(hedera-services 293, flow-go 249, stacks-core 281, radix-scrypto 101) PLUS two fresh
unmined candidates from cycle63's next-cycle list: `celestiaorg/celestia-app` (305 authors)
and `babylonlabs-io/babylon` (87 authors). 1316 raw author|email → 143 candidates after
filter → 122 after name-dedup + manual-skip → 10 inserted (balanced hedera/flow/radix/stacks).

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Andrii | Slisarchuk | andriyslisarchuk@gmail.com | flow-go | crypto,flow,developer | 238367079 |
| Illia | Malachyn | illia.malachyn@gmail.com | flow-go | crypto,flow,developer | 238367080 |
| Michal | Zajda | zajdamichal@gmail.com | radix-scrypto | crypto,radix,developer | 238367081 |
| Diego | Santos | diegomrsantos@gmail.com | radix-scrypto | crypto,radix,developer | 238367082 |
| Georgi | Lazarov | glazarov95@gmail.com | hedera-services | crypto,hedera,developer | 238367083 |
| Daniel | Ivanov | daniel.k.ivanov95@gmail.com | hedera-services | crypto,hedera,developer | 238367084 |
| Nikolay | Atanasow | n.atanasow94@gmail.com | hedera-services | crypto,hedera,developer | 238367085 |
| Bilyana | Gospodinova | bilyana.gospodinova14@gmail.com | hedera-services | crypto,hedera,developer | 238367086 |
| Nikos | Baxevanis | nikos.baxevanis@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 238367087 |
| Bastian | Müller | bastian@turbolent.com | flow-go | crypto,flow,developer | 238367088 |

## Reservoir Status (post-cycle)

- `hashgraph/hedera-services` — still ~15+ personal gmail remaining (Stefan Stefanov,
  Konstantina Blazhukova, Kristiyan Selveliev, Vasil Boyadzhiev, Suvrat Acharya, Ivan Ivanov,
  Ray Juang, Yoan Sredkov, Zhivko Petkov, Vinicius Souza, Harsh Sawarkar, Chinmay Chaudhari,
  Diogo Pereira, Albert Tam, Kim Rader, Samson Goddy, Tung Leo, etc.).
- `onflow/flow-go` — still ~15+ remaining (Khalil Claybon, Andrew Meyer, Nozim Mehrubonov,
  Ocean Cheung, Peter Siemens, Royston Tauro, Simon Zhu, Uliana Andrukhiv, William Dias,
  Yago Perez, Alexey Ivanov, John Adler, Taras Maliarchuk, etc.). NOTE: Illia Malachyn has a
  SECOND email variant illya.malachyn@gmail.com — do not insert (same person).
- `stacks-network/stacks-core` — still ~15+ remaining (Arturs Kirtovskis, Brady Ouren,
  Francesco Leacche, Jeff Bencin, Jesus Najera, Pavitthra Pandurangan, Reed Rosenbluth,
  Stjepan Golemac, Dan Trevino, Matteo Almanza, Cyle Witruk, Guy Lepage, Joey Yandle, etc.).
- `radixdlt/radixdlt-scrypto` — small remaining pool mostly done (Michal Zajda + Diego Santos
  captured this cycle). ~2-3 personal custom domains remain (Florian Pieper @pieper.ai,
  Robert Horvath @nyar.eu). Low priority.
- `celestiaorg/celestia-app` — ⭐ FRESH RESERVOIR (305 authors). Did NOT pick any this cycle
  (prioritized the known reservoirs). Needs a full candidate-extraction pass next cycle —
  should yield 5-10 fresh. HIGH PRIORITY for cycle65.
- `babylonlabs-io/babylon` — ⭐ FRESH (87 authors). Small pool, mostly @babylonlabs.io corporate.
  ~2-5 personal gmail likely. Medium priority.

## Name/email mismatch flags (verified/skip this cycle)

- Ardit Marku (markoupetr@gmail.com), Peter Kim (unghuuduc@gmail.com), Tom Haile
  (bradford.haile@gmail.com), Scott Wild (scott.mcclellan@gmail.com), Fangyu Gai
  (greferry@gmail.com) — all skipped (email local-part ≠ name).
- Busy Code / busycoding@hotmail.com, Darryl PAU, Lorsmirq Benton, James Niken, Alex Pikme,
  Afounso Souza, otc group, Mark Diloff — pseudonym/suspicious, skipped.
- Don Park surfaced under a SECOND email (donp@donp.org) — name-dedup caught the cycle62 insert
  (don.park@gmail.com), skipped. Confirms name-dedup against existing crypto-scout names works.

## Notes

- name-dedup pass against the 951 existing crypto-scout (first,last) names (normalized:
  strip apostrophes/periods, NFKD unicode, hyphen→space) caught the Don Park cross-email dupe.
  This is a cheap supplement to email-dedup — add to every cycle.
- CTE `INSERT ... RETURNING id, primary_email` → secondary `INSERT INTO emails SELECT ...`
  pattern: 10/10 clean, atomic, zero name-lookups on the 210M-row people table.
- `celestiaorg/celestia-app` is the freshest high-volume reservoir — mine it FIRST next cycle.

## Next-cycle repos (cycle65)

1. **celestiaorg/celestia-app** — FIRST full candidate-extraction pass (305 authors, fresh).
2. **babylonlabs-io/babylon** — small fresh pool, finish in one pass.
3. **hashgraph/hedera-services** — continue ~15+ remaining gmail.
4. **onflow/flow-go** — continue ~15+ remaining gmail.
5. **stacks-network/stacks-core** — continue ~15+ remaining gmail.
