# Cycle 66 — celestia-app/babylon continue + hedera/flow-go/stacks resume (10 leads)

Date: Aug 20, 2026 (crypto-scout cron)
DB: 971 → 981 (10 net-new)

## Strategy

Continued mining the two freshest reservoirs (celestia-app, babylon) from cycle65 plus resumed
the three full-history reservoirs (hedera-services, flow-go, stacks-core) that got zero picks last
cycle. All five cloned via `--filter=blob:none --no-checkout` full-history in PARALLEL (background),
which worked clean in cron. 102 fresh candidates after email+name dedup against the full
`people.emails` dump (7.5M rows); 10 inserted after dropping cycle65's confirmed-pseudonym list.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Damian | Nolan | damiannolan@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 241508749 |
| Josh | Komoroske | jdkomo@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 241508750 |
| Håvard | Estensen | haavard.ae@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 241508751 |
| Qiuhao | Li | qiuhao.li@outlook.com | babylon | crypto,bitcoin,defi,developer | 241508752 |
| Aaron | Chen | aarondongchen@gmail.com | babylon | crypto,bitcoin,defi,developer | 241508753 |
| Samson | Goddy | samsongoddy@gmail.com | hedera-services | crypto,developer | 241508754 |
| Khalil | Claybon | kclaybon1@gmail.com | flow-go | crypto,developer | 241508755 |
| Peter | Siemens | peterjsiemens@gmail.com | flow-go | crypto,developer | 241508756 |
| Jeff | Bencin | jeff.bencin@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 241508757 |
| Francesco | Leacche | francescoleacche@gmail.com | stacks-core | crypto,bitcoin,stacks,developer | 241508758 |

## Reservoir Status (post-cycle)

- `celestiaorg/celestia-app` — still the richest active reservoir. ~12+ personal gmail remaining:
  Emmanuel Odeke, Josh Bowen, Josh Komoroske✓, Manav Aggarwal, Vlad Krinitsyn, Luke Ma,
  Rahul Ghangas, Tien Nguyen, Mukul Kolpe, Arya Nair, Artem Bogomaz, Nikhil Sharma,
  Mikhail Rakhmanov, Biswarghya Biswas, Håvard Estensen✓, Damian Nolan✓. Mine again next cycle.
- `babylonlabs-io/babylon` — ~2 remaining (Vladislav Varadinov, Sam Ricotta). Finish next cycle.
- `hashgraph/hedera-services` — ~15+ remaining (Stefan Stefanov, Konstantina Blazhukova,
  Kristiyan Selveliev, Vasil Boyadzhiev, Suvrat Acharya, Ivan Ivanov, Ray Juang, Yoan Sredkov,
  Zhivko Petkov, Vinicius Souza, Harsh Sawarkar, Chinmay Chaudhari, Diogo Pereira, Albert Tam,
  Kim Rader, Tung Leo). 1 picked this cycle.
- `onflow/flow-go` — ~15+ remaining (Khalil Claybon✓, Andrew Meyer, Nozim Mehrubonov, Ocean Cheung,
  Peter Siemens✓, Royston Tauro, Simon Zhu, Uliana Andrukhiv, William Dias, Yago Perez,
  Taras Maliarchuk, Daniel Holmes, Tom Haile, Leon Yu, Lokesh Kohli, Benjamin Meter). 2 picked.
- `stacks-network/stacks-core` — ~15+ remaining (Arturs Kirtovskis, Brady Ouren, Francesco Leacche✓,
  Jeff Bencin✓, Jesus Najera, Pavitthra Pandurangan, Reed Rosenbluth, Stjepan Golemac,
  Dan Trevino, Matteo Almanza, Cyle Witruk, Guy Lepage, Joey Yandle, Victor Serrat, Tian Pan,
  Rod Coelho). 2 picked.

## New name/email mismatch flags (skip next cycle)

- `Cirrus Gai` = `Fangyu Gai` (SAME email greferry@gmail.com, two names — SKIP both; handle confusion).
- `otc group <coalbocman632@gmail.com>` — group pseudonym, SKIP.
- `Scott Wild <scott.mcclellan@gmail.com>` — name/email mismatch, SKIP.
- `Tung Bui` (celestia-app) = `Tung Leo` (hedera) — SAME email tung.bquang@gmail.com, pick once.
- `Deyan Dimitrov <dikelito@tutamail.com>` — real name + handle email, acceptable if needed.

## Notes

- 7.5M-row email dump loaded fine into a Python `set` for dedup (~1-2s) — no need to filter to
  crypto-scout source only; dedup against ALL emails to catch cross-source dupes.
- The `PERSONAL_DOMAINS` whitelist + `CORPORATE_SUFFIXES` blocklist in the processing script
  cleanly separated 102 candidates from 1215 raw authors across 5 repos.
- CTE `INSERT ... RETURNING id` → `INSERT INTO emails SELECT ...` pattern: 10/10 clean, atomic,
  no id-gap this cycle (ids 241508749-241508758 contiguous).

## Next-cycle repos (cycle67)

1. **celestiaorg/celestia-app** — finish the ~12 remaining personal gmail (still highest volume).
2. **babylonlabs-io/babylon** — finish last ~2.
3. **hashgraph/hedera-services** — continue ~15+ remaining.
4. **onflow/flow-go** — continue ~15+ remaining.
5. **stacks-network/stacks-core** — continue ~15+ remaining.
