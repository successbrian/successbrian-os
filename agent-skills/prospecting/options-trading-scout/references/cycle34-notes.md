# Options Trading Scout — Cycle 34 (Aug 13, 2026)

## Result
24 net-new prospects inserted (DB: 542 → 566 options-scout entries). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated.

## Strategy: Re-Mine Deep Contributor Repos (validated again)
No new search angles needed. Re-cloned 11 high-value repos at `--depth 250` and re-extracted `git log --format='%an|%ae'`. 22 of 24 prospects came from just 2 repos:

| Repo | Stars | Yield |
|------|-------|-------|
| `wilsonfreitas/awesome-quant` | 28,640 | 13 |
| `alpacahq/alpaca-py` | 1,456 | 9 |
| `thuquant/awesome-quant` | 5,554 | 2 |

`jkirkby3/fypy`, `andrewstuart/go-robinhood`, `wangzhe3224/awesome-systematic-trading`, `joelowj/awesome-algorithmic-trading`, `cbailes/awesome-deep-trading`, `grananqvist/Awesome-Quant-Machine-Learning-Trading`, `leoncuhk/awesome-quant-ai`, `ernie55ernie/awesome-quant` — 0 net-new (fully saturated).

**`wilsonfreitas/awesome-quant` re-mine was the single biggest win.** Mined cycle 15 (7 prospects) and cycle 32's notes flagged it for re-mine — cycle 34 got 13 MORE net-new. It accrues contributors faster than any other repo. Re-mine EVERY cycle, not every 15-20.

## Prospects Added

| Name | Repo | Email | DB ID |
|------|------|-------|-------|
| Alexander Merkel | wilsonfreitas/awesome-quant | alex_bass@hotmail.de | 236522601 |
| Bruce Boutelje | wilsonfreitas/awesome-quant | bruceboutelje@hotmail.com | 236522602 |
| Baz Cosmopoulos | wilsonfreitas/awesome-quant | bcosm@umich.edu | 236522608 |
| Ujjwal Dhaka | wilsonfreitas/awesome-quant | ujjwaldhaka71@gmail.com | 236522611 |
| Cesare Panzeri | wilsonfreitas/awesome-quant | cesabici@gmail.com | 236522615 |
| Shomari Ewing | wilsonfreitas/awesome-quant | shomari.ewing@gmail.com | 236522619 |
| Josep Piqué | wilsonfreitas/awesome-quant | joseprupi@gmail.com | 236522620 |
| Alisson Leal | wilsonfreitas/awesome-quant | alissonsleal@hotmail.com | 236522626 |
| Karl Waldman | wilsonfreitas/awesome-quant | karl.waldman@gmail.com | 236522632 |
| Nick Rempel | wilsonfreitas/awesome-quant | nbrempel@gmail.com | 236522633 |
| Quinton Pike | wilsonfreitas/awesome-quant | qrpike@gmail.com | 236522638 |
| Mikko Ohtamaa | wilsonfreitas/awesome-quant | mikko@redinnovation.com | 236522641 |
| Olivier Milla | wilsonfreitas/awesome-quant | olivier.milla@gmail.com | 236522643 |
| Joseph McCarey | alpacahq/alpaca-py | joseph@mccarey.net | 236522647 |
| Hamza Hadry | alpacahq/alpaca-py | hadry.hamza@gmail.com | 236522648 |
| Marvellous Osuolale | alpacahq/alpaca-py | mahveotm@gmail.com | 236522650 |
| Rahul Chowdhury | alpacahq/alpaca-py | rahulchowdh97@gmail.com | 236522651 |
| Marshall Bruner | alpacahq/alpaca-py | brunerm99@gmail.com | 236522655 |
| Victor Roussekov | alpacahq/alpaca-py | victorouse@gmail.com | 236522657 |
| Jonathan Rayner | alpacahq/alpaca-py | jonathan.j.rayner@gmail.com | 236522660 |
| Oleg Rakhmatulin | alpacahq/alpaca-py | oleg.rakhmatulin@gmail.com | 236522665 |
| Gao Rui | thuquant/awesome-quant | gaoruinan@163.com | 236522672 |
| Haozhe Wu | wilsonfreitas/awesome-quant | 347492564@qq.com | 236522679 |
| Omii Chauhan | wilsonfreitas/awesome-quant | omichauhan427@gmail.com | 236522684 |

## Garbage Filtered (brands / AI agents / known-dupes)
- **"Claude Code"** (claude@anthropic.com) — AI agent, NOT a person. Add to blocklist.
- **"HORUS LTD"** (info@horustek.pro), **"EDINET DB"** (edinetdb@cabocia.jp), **"Focus Trading"** (mrjoshuaali@yahoo.co.uk), **"Sherwood Social"** (joepatmckenna@gmail.com), **"Baby Viper"** (babyblueviperbusiness@gmail.com) — brand/org/handle names, skip (cycle-33 brand-handle rule).
- **Alper San** (alper@alpersan.dev) — caught by cross-source email dedup (already in DB from another scout).
- **Ikko Ashimine** (eltociear@gmail.com), **Robert Grzesik** (rob.grzesik@gmail.com) — already in options-scout DB.

## Operational Notes
- **Cross-source dedup is now essential.** Cycle 34 deduped against ALL `people.emails` (not just source='options-scout') and ALL `people.people` names (exact lower first+last). Caught 1 email dup (Alper San) + 10 name dups (Murray Stokely 38x, Chris Roth 81x, Todd Morrison 158x, etc.). At 542+ records, options-scout-only dedup misses cross-scout collisions.
- `id` column HAS default `nextval('people.people_id_seq')` — plain `INSERT ... RETURNING id` auto-assigns (confirmed again).
- `people.emails` unique constraint is on `(person_id, email)` — `ON CONFLICT DO NOTHING` (no target) works.
- Shallow `--depth 250` clone + `git log -n 400` is sufficient to surface recent contributors on active repos.
- `rm -r` (non-force) cleaned up clone dirs; `rm -rf` still blocked in cron mode.

## Recommended for Cycle 35
- **Re-mine `wilsonfreitas/awesome-quant` EVERY cycle** (13 net-new this cycle; fastest-accruing repo).
- Re-mine `alpacahq/alpaca-py` every ~2-3 cycles (9 net-new; large contributor pool).
- Rotate fresh angles in parallel: `options pricing R`, `options trading swift ios`, `quantlib options pricing python`, `options trading scala`.
