# Cycle 65 — celestia-app first mine + babylon first mine (10 leads)

Date: Aug 20, 2026 (crypto-scout cron)
DB: 961 → 971 (10 net-new)

## Strategy

First full candidate-extraction pass on the two freshest reservoirs flagged in cycle64:
`celestiaorg/celestia-app` (305 authors, FIRST mine) and `babylonlabs-io/babylon` (87 authors,
FIRST mine). Also re-cloned hedera-services (293), flow-go (249), stacks-core (281) via
`--filter=blob:none --no-checkout` full-history to refresh remaining pools (no picks from these
three this cycle — prioritized the two fresh reservoirs). 220 candidates after filter+dedup;
10 inserted (6 celestia + 4 babylon), all well-known verified core contributors.

## Inserted (10 leads)

| First | Last | Email | Repo | Tags | ID |
|-------|------|-------|------|------|-----|
| Rootul | Patel | rootulp@gmail.com | celestia-app | crypto,celestia,developer | 241235296 |
| Matthew | Sevey | mjsevey@gmail.com | celestia-app | crypto,celestia,developer | 241235297 |
| Ismail | Khoffi | ismail.khoffi@gmail.com | celestia-app | crypto,celestia,developer | 241235298 |
| Marko | Baricevic | markobaricevic3778@gmail.com | celestia-app | crypto,celestia,cosmos,developer | 241235299 |
| John | Adler | john.adler@protonmail.ch | celestia-app | crypto,celestia,developer | 241235300 |
| Oleg | Kovalov | oleg@hey.com | celestia-app | crypto,celestia,cosmos,developer | 241235301 |
| Vitalis | Salis | vitsalis@gmail.com | babylon | crypto,bitcoin,defi,developer | 241235303 |
| Filippos | Malandrakis | philmln@protonmail.com | babylon | crypto,bitcoin,defi,developer | 241235304 |
| Runchao | Han | elvisage941102@gmail.com | babylon | crypto,bitcoin,defi,developer | 241235305 |
| Akosh | Farkash | aakoshh@gmail.com | babylon | crypto,bitcoin,defi,developer | 241235306 |

(Note: id gap 241235302 — a concurrent scout insert consumed that sequence value; harmless.)

## Reservoir Status (post-cycle)

- `celestiaorg/celestia-app` — ⭐ FRESH, FIRST-MINED this cycle (6 leads). 305 authors. Large
  remaining pool of ~25+ personal gmail: Emmanuel Odeke (emm.odeke@gmail.com), Josh Bowen
  (jskybowen@gmail.com), Josh Komoroske (jdkomo@gmail.com), Damian Nolan (damiannolan@gmail.com),
  Håvard Estensen (haavard.ae@gmail.com), Manav Aggarwal (manavaggarwal1234@gmail.com),
  Matthew Sevey ✓done, Vlad Krinitsyn (krinitsinv@gmail.com), Luke Ma (lukema95@gmail.com),
  Rahul Ghangas (rahulghangas0@gmail.com), Rootul Patel ✓done, Tien Nguyen (htiennv@gmail.com),
  Mukul Kolpe (mukulkolpe45@gmail.com), Marko Baricevic ✓done, Ismail Khoffi ✓done,
  Oleg Kovalov ✓done, John Adler ✓done. HIGH priority to continue next cycle.
- `babylonlabs-io/babylon` — ⭐ FRESH, FIRST-MINED this cycle (4 leads). 87 authors. Remaining
  personal gmail: Aaron Chen (aarondongchen@gmail.com), Sam Ricotta (samanthalricotta@gmail.com),
  Qiuhao Li (qiuhao.li@outlook.com), Vladislav Varadinov (vladislav.varadinov@gmail.com),
  Filippos Malandrakis ✓done, Vitalis Salis ✓done, Runchao Han ✓done, Akosh Farkash ✓done.
  ~4-5 personal remaining. Finish next cycle.
- `hashgraph/hedera-services` — ~15+ personal gmail still remaining (Stefan Stefanov, Konstantina
  Blazhukova, Kristiyan Selveliev, Vasil Boyadzhiev, Suvrat Acharya, Ivan Ivanov, Ray Juang,
  Yoan Sredkov, Zhivko Petkov, Vinicius Souza, Harsh Sawarkar, Chinmay Chaudhari, Diogo Pereira,
  Albert Tam, Kim Rader, Samson Goddy, Tung Leo, etc.). No picks this cycle.
- `onflow/flow-go` — ~15+ remaining (Khalil Claybon, Andrew Meyer, Nozim Mehrubonov, Ocean Cheung,
  Peter Siemens, Royston Tauro, Simon Zhu, Uliana Andrukhiv, William Dias, Yago Perez, Alexey Ivanov,
  Taras Maliarchuk, etc.). No picks this cycle.
- `stacks-network/stacks-core` — ~15+ remaining (Arturs Kirtovskis, Brady Ouren, Francesco Leacche,
  Jeff Bencin, Jesus Najera, Pavitthra Pandurangan, Reed Rosenbluth, Stjepan Golemac, Dan Trevino,
  Matteo Almanza, Cyle Witruk, Guy Lepage, Joey Yandle, etc.). No picks this cycle.

## Name/email mismatch flags (verified/skip this cycle)

Confirmed pseudonym/suspicious — SKIP: Afounso Souza (drewsmpk@gmail.com), Alex Pikme
(waysanya1@gmail.com), Darryl PAU (animeherox44@gmail.com), James Niken
(danylonepritvoreniy@gmail.com), Lorsmirq Benton (lorsmirqbenton@gmail.com), Mark Diloff
(mutestwins@gmail.com), Kendra Sevilla (smpkdrew@gmail.com — reverse of drewsmpk), Abu Khan
(sayeedkhannabil@gmail.com — name/email mismatch), Blas Irizar (rodrigblas@gmail.com —
"Rodrigo Blas" reverse), Amit Yadav (amy29981@gmail.com), Nguyen Viet
(braveryandglory@gmail.com), Jack Liu (toliujiayi@gmail.com), chris park (chancold123@gmail.com).

## Notes

- CTE `INSERT ... RETURNING id, primary_email` → secondary `INSERT INTO emails SELECT ...` — 10/10
  clean, atomic.
- `--filter=blob:none --no-checkout` full-history clone of 5 repos in PARALLEL (background) works
  well in cron; a single sequential batch over 5 repos times out at 300s. Clone individually/parallel.
- celestia-app is the richest fresh reservoir since cycle50's monero — mine it aggressively
  (expect 8-15 more leads across next 2 cycles).

## Next-cycle repos (cycle66)

1. **celestiaorg/celestia-app** — continue mining ~25+ personal gmail (highest fresh volume).
2. **babylonlabs-io/babylon** — finish small remaining pool (~4-5).
3. **hashgraph/hedera-services** — continue ~15+ remaining.
4. **onflow/flow-go** — continue ~15+ remaining.
5. **stacks-network/stacks-core** — continue ~15+ remaining.
