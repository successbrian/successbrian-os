# Cycle 68 — continue stacks/celestia/hedera/flow (10 leads)

Date: Aug 21, 2026 (crypto-scout cron)
DB: 991 → 1001 (10 net-new, crossed 1,000 milestone)

## Strategy

Reused the cycle67 full-history clones (`--filter=blob:none --no-checkout`) in /tmp —
no re-clone needed. Regenerated dedup dumps fresh from DB (all_emails.txt 7.53M rows +
991 crypto-scout names). 80 fresh candidates after email+name dedup against the live DB.
Picked 10 balanced across all four active reservoirs, all from cycle67's documented
"remaining" pools. Skipped cycle67/66 mismatch-flagged names (Chinmay Chaudhari,
Ken Liao, Matteo Almanza, Scott Wild, Tung Bui/Tung Leo dup, Yarik's gmail variant).

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Chris | Guimaraes | cguimaraes.br@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245367522 |
| Anthony | Caccia | anthonycaccia24@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245367523 |
| Arturs | Kirtovskis | arturs.kirtovskis@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245367524 |
| Yarik | Bratashchuk | yarikbratashchuk@protonmail.com | celestia-app | crypto,celestia,cosmos,developer | 245367525 |
| Mikhail | Rakhmanov | rakhmanov.m@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 245367526 |
| Nikhil | Sharma | nikhilsharma230303@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 245367527 |
| Lazar | Petrovic | lpetrovic05@gmail.com | hedera-services | crypto,hedera,developer | 245367528 |
| Vinicius | Souza | viniciusjssouza@gmail.com | hedera-services | crypto,hedera,developer | 245367529 |
| Taras | Maliarchuk | maliarchuk@gmail.com | flow-go | crypto,flow,developer | 245367530 |
| Nozim | Mehrubonov | nozim.mehrubonov@gmail.com | flow-go | crypto,flow,developer | 245367531 |

## Reservoir Status (post-cycle)

- `stacks-network/stacks-core` — still largest remaining pool. Fresh candidates this cycle
  (21) included: Joey Yandle, Cyle Witruk, Pavitthra Pandurangan, Reed Rosenbluth,
  Dan Trevino, Tian Pan, Odin Omdal, Olivier Bondu, Rod Coelho, Amit Jaiswal, Guy Lepage,
  Pandu Rao, Hassan Mehmood, Parikalp Bhardwaj. ~11 remain. Continue next cycle.
- `celestiaorg/celestia-app` — 26 fresh candidates this cycle. Clean remaining: Bhuswarna
  Kashyap, Ping Shuijie, Arya Nair, Mukul Kolpe, Artem Bogomaz, Luke Ma, Biswarghya Biswas,
  Blas Irizar. Several mismatch/throwaway emails flagged (James Niken, Alex Pikme,
  Kendra Sevilla/Afounso Souza, Darryl PAU, Mark Diloff, Abu Khan, Amit Yadav, Nguyen Viet,
  otc group). ~8 clean remaining. Continue.
- `hashgraph/hedera-services` — 18 fresh. Clean remaining: Suvrat Acharya, Diogo Pereira,
  Hamza Elzarw, Vasil Boyadzhiev, Harsh Sawarkar, Ivan Ivanov, Zhivko Petkov,
  Kristiyan Selveliev, Deyan Dimitrov (tutamail), Georgi Georgiev, Kim Rader, Ray Juang,
  Albert Tam, Yoan Sredkov. ~14 remaining. Continue.
- `onflow/flow-go` — 15 fresh. Clean remaining: Josh Hannan, William Dias, Simon Zhu,
  Leon Yu, Andrew Meyer, Daniel Holmes, Lokesh Kohli, Yago Perez, Benjamin Meter,
  Diego Aranha, Ardit Marku (markoupetr — check mismatch). ~11 remaining. Continue.

## Name/email mismatch flags (skip or verify next cycle)

- `Ardit Marku <markoupetr@gmail.com>` — "markoupetr" ≠ "marku". Possible mismatch.
- `Tung Leo <tung.bquang@gmail.com>` = `Tung Bui` (celestia-app) — same email, pick once.
- `Fangyu Gai <greferry@gmail.com>` = Cirrus Gai (cycle66) — same email.
- `Victor Serrat <lacabra@gmail.com>` — handle email, real name (Stacks). Acceptable.

## Notes

- 1,000-lead milestone crossed (991→1001).
- Reusing existing full-history clones saved ~5 min of clone time; only regenerated
  dedup dumps + re-ran filter.
- CTE `INSERT ... RETURNING id` → `INSERT INTO emails SELECT ... ON CONFLICT DO NOTHING`
  pattern: 10/10 clean, contiguous IDs (245367522-245367531).

## Next-cycle repos (cycle69)

1. **stacks-network/stacks-core** — ~11 remaining personal. Bias picks here.
2. **celestiaorg/celestia-app** — ~8 clean remaining (declining).
3. **hashgraph/hedera-services** — ~14 remaining.
4. **onflow/flow-go** — ~11 remaining.
5. **OPEN A FRESH L1** — yields are thinning. Candidates (unmined): `dfinity/ic`,
   `radixdlt/radixdlt-scrypto` (rdx.works corporate — low), `tezos/tezos`,
   `aptos-labs/aptos-core` (re-mine), `sei-protocol/sei-chain` (depth 200).
