# Cycle 67 — finish celestia/babylon + continue hedera/flow/stacks (10 leads)

Date: Aug 20, 2026 (crypto-scout cron)
DB: 981 → 991 (10 net-new)

## Strategy

Resumed the five active reservoirs from cycle66 via `--filter=blob:none --no-checkout`
full-history clone (PARALLEL, background). 1215 raw authors → 77 candidates after email+name
dedup against the full 7.5M-row `people.emails` dump and the 981 existing crypto-scout names.
Picked 10 balanced across all five repos, all from cycle66's documented "remaining" pools.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Josh | Bowen | jskybowen@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 241521464 |
| Manav | Aggarwal | manavaggarwal1234@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 241521465 |
| Rahul | Ghangas | rahulghangas0@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 241521466 |
| Sam | Ricotta | samanthalricotta@gmail.com | babylon | crypto,bitcoin,defi,developer | 241521467 |
| Vladislav | Varadinov | vladislav.varadinov@gmail.com | babylon | crypto,bitcoin,defi,developer | 241521468 |
| Stefan | Stefanov | stefan.stefanooov@gmail.com | hedera-services | crypto,hedera,developer | 241521469 |
| Konstantina | Blazhukova | konstantina.blajukova@gmail.com | hedera-services | crypto,hedera,developer | 241521470 |
| Royston | Tauro | tauro.royston@gmail.com | flow-go | crypto,flow,developer | 241521471 |
| Uliana | Andrukhiv | u.andrukhiv@gmail.com | flow-go | crypto,flow,developer | 241521472 |
| Stjepan | Golemac | stjepan.golemac@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 241521473 |

## Reservoir Status (post-cycle)

- `babylonlabs-io/babylon` — ✅ DRAINED (both remaining picks captured: Sam Ricotta,
  Vladislav Varadinov). No further personal-domain authors.
- `celestiaorg/celestia-app` — still richest, ~13 personal remaining: Artem Bogomaz,
  Arya Nair, Biswarghya Biswas, Luke Ma, Mikhail Rakhmanov, Mukul Kolpe, Nikhil Sharma,
  Nina Barbakadze, Ping Shuijie, Tien Nguyen, Vlad Krinitsyn, Yarik Bratashchuk (⚠️ 2 emails),
  Bhuswarna Kashyap. Mine again next cycle.
- `hashgraph/hedera-services` — ~13 remaining: Albert Tam, Diogo Pereira, Georgi Georgiev,
  Hamza Elzarw, Harsh Vinod Sawarkar, Ivan Ivanov, Kim Rader, Kristiyan Selveliev,
  Lazar Petrovic, Ray Juang, Suvrat Acharya, Vasil Boyadzhiev, Vinicius Souza, Yoan Sredkov,
  Zhivko Petkov, Deyan Dimitrov (tutamail, acceptable).
- `onflow/flow-go` — ~13 remaining: Andrew Meyer, Benjamin Van Meter, Brian Ho,
  Daniel Holmes, Diego de Freitas Aranha, Josh Hannan, Leon Yu, Lokesh Kohli,
  Nozim Mehrubonov, Ocean Cheung, Simon Zhu, Taras Maliarchuk, William Dias, Yago Perez.
- `stacks-network/stacks-core` — ~19 remaining (LARGEST remaining single pool): Arturs Kirtovskis,
  Anthony Caccia, Brady Ouren, Chris Guimarães, Cyle Witruk, Dan Trevino, Guy Lepage,
  Hassan Mehmood, Jesus Najera, Joey Yandle, Matteo Almanza, Odin Hørthe Omdal,
  Olivier Bondu, Pandu Rao, Parikalp Bhardwaj, Pavitthra Pandurangan, Reed Rosenbluth,
  Rod Coelho, Tian Pan, Victor Grau Serrat, Amit Kumar Jaiswal.

## Name/email mismatch flags (skip or verify next cycle)

- `Chinmay Chaudhari <sarvasvachaudhari55555@gmail.com>` — local-part "sarvasva" ≠ "chinmay". SKIP.
- `Ken Liao <yukanliao@gmail.com>` — "yukan" ≠ "ken". Possible mismatch.
- `Matteo Almanza <matteojug@gmail.com>` — "jug" ≠ "almanza". Possible mismatch.
- `Brady Ouren <tippenein@gmail.com>` — "tippenein" = handle, not name. Verify.
- `Yarik Bratashchuk` — TWO emails (yarik.bratashchuk@gmail.com + yarikbratashchuk@protonmail.com).
  Same person — pick the ProtonMail variant once, insert only one.
- `Joey Yandle <xoloki@gmail.com>`, `Tian Pan <puncsky@gmail.com>` — known-handle emails,
  real names confirmed (Stacks core). Acceptable.
- `Deyan Dimitrov <dikelito@tutamail.com>` — real name + handle email. Acceptable if needed.

## Notes

- babylon reservoir fully drained this cycle — remove from next-cycle rotation.
- stacks-core is now the largest remaining personal-email pool (~19) — bias picks toward it.
- CTE `INSERT ... RETURNING id` → `INSERT INTO emails SELECT ... ON CONFLICT DO NOTHING`
  pattern: 10/10 clean, no id-gap (241521464-241521473 contiguous).

## Next-cycle repos (cycle68)

1. **stacks-network/stacks-core** — largest remaining pool (~19 personal). Bias picks here.
2. **celestiaorg/celestia-app** — continue ~13 remaining (still high volume).
3. **hashgraph/hedera-services** — continue ~13 remaining.
4. **onflow/flow-go** — continue ~13 remaining.
5. (Optionally open a fresh L1 ecosystem if yields dip — see SKILL.md unmined candidates.)
