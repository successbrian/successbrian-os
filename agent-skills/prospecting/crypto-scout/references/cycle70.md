# Cycle 70 — stacks-core bias + celestia/hedera/flow (10 leads)

Date: Aug 21, 2026 (crypto-scout cron)
DB: 1011 → 1021 (10 net-new)

## Strategy

Reused cycle67 full-history clones + author dumps in /tmp (no re-clone). Regenerated
dedup dumps fresh from live DB (`cs_emails.txt` 1016 rows + `cs_names.txt` 1011 names),
re-ran `/tmp/cs_filter.py` → 71 fresh candidates. Picked 10, biasing stacks-core (the
largest remaining clean pool) and avoiding every cycle69 mismatch/throwaway flag.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Amit | Jaiswal | amitkumarj441@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245681941 |
| Dan | Trevino | dantrevino@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245681942 |
| Odin | Omdal | odin.omdal@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245681943 |
| Olivier | Bondu | olivier.bondu@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245681944 |
| Pandu | Rao | pandu.rao@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245681945 |
| Tian | Pan | puncsky@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 245681946 |
| Evan | Forbes | evan.samuel.forbes@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 245681947 |
| Emmanuel | Odeke | emm.odeke@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 245681948 |
| Diogo | Pereira | diogper.94@gmail.com | hedera-services | crypto,hedera,developer | 245681949 |
| Andrew | Meyer | ajm9088@gmail.com | flow-go | crypto,flow,developer | 245681950 |

## Reservoir Status (post-cycle)

- `stacks-network/stacks-core` — 17 fresh, 6 picked. Clean remaining: Guy Lepage,
  Hassan Mehmood, Parikalp Bhardwaj, Rod Coelho, Takashi Hatake, Victor Serrat
  (lacabra@gmail.com). ~6 clean remain (plus flagged Scott Wild, Ken Liao, Matteo
  Almanza). Starting to thin — deepen or open fresh next cycle.
- `celestiaorg/celestia-app` — 23 fresh, 2 picked. Clean remaining: Arya Nair,
  Biswarghya Biswas, Luke Ma, Mukul Kolpe, Nina Barbakadze, Ping Shuijie, Tien Nguyen,
  Vlad Krinitsyn. ~8 clean remain.
- `hashgraph/hedera-services` — 17 fresh, 1 picked. Clean remaining: Albert Tam,
  Georgi Getz, Hamza Elzarw, Harsh Sawarkar, Ivan Ivanov, Kim Rader, Kristiyan
  Selveliev, Ray Juang, Tanner Ferguson, Vasil Boyadzhiev, Venilin Vasilev,
  Yoan Sredkov, Zhivko Petkov. ~13 clean remain — richest pool now.
- `onflow/flow-go` — 14 fresh, 1 picked. Clean remaining: Benjamin Meter, Brian Ho,
  Ian Um, Leon Yu, Lokesh Kohli, Simon Zhu, Yago Perez. ~7 clean remain.

## Mismatch/throwaway flags (skip next cycle)

- **Ikko Ashimine (eltociear@gmail.com)** — appears in BOTH stacks + hedera dumps.
  Mass GitHub typo-fixer, not crypto-focused. Skip permanently.
- celestia throwaways (cycle69, still present): James Niken, Alex Pikme, Kendra
  Sevilla + Afounso Souza (dup drewsmpk@gmail.com), Darryl Pau, Mark Diloff,
  Amit Yadav, Nguyen Viet, Otc Group, Abu Khan (real name "Abu Sayeed Khan").
- celestia uncertain (NEW this cycle): Blas Irizar (email rodrigblas@gmail.com —
  name/email mismatch), Đỗ Hoàng (non-ASCII first name), Lorsmirq Benton
  (pseudonym-looking).
- hedera mismatch: Chinmay Chaudhari, Tung Leo (dup of Tung Bui).
- flow mismatch/uncertain (NEW): Ardit Marku (markoupetr), Fangyu Gai (greferry dup
  of Cirrus Gai), Eng Jun (reversed?), Francois Dapper ("Dapper" yellow flag),
  Oocean Cheung ("Oocean" odd), Tom Haile (email bradford.haile — name mismatch).
- stacks mismatch: Scott Wild (scott.mcclellan), Ken Liao, Matteo Almanza.

## Notes

- CTE `WITH p AS (INSERT ... RETURNING id) INSERT INTO emails SELECT ... FROM p
  ON CONFLICT DO NOTHING` pattern: 10/10 clean, contiguous ids (245681941–245681950).
  Confirmed reusable.
- Cross-source email point-lookup against full `people.emails` (2.48M distinct)
  returned empty for all 10 picks before insert — no cross-source collisions.

## Next-cycle repos (cycle71)

1. **hashgraph/hedera-services** — ~13 clean remain (now richest pool). Bias here.
2. **celestiaorg/celestia-app** — ~8 clean remain.
3. **onflow/flow-go** — ~7 clean remain.
4. **stacks-network/stacks-core** — ~6 clean remain (thinning — consider re-dump
   at greater depth, or retire).
5. **OPEN A FRESH L1** — yields thinning across all four reservoirs. Unmined
   candidates: `sei-protocol/sei-chain` (depth 200), `aptos-labs/aptos-core`
   (deeper re-mine), `dfinity/ic` (retry), `tezos/tezos` (retry).
