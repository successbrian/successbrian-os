# Forex Scout Session: 2026-08-27 (JAN-2026 window — Tier 92)

## Objective
Mine the Jan 2026 window (`created:2026-01-01..2026-01-31`) — the "next untapped" flagged by Tier 91 (Feb) and Tier 90 (Mar).

## Terms & Totals
| Term | Total |
|------|-------|
| forex | 671 |
| mt5 | 239 |
| xau (169) | 169 |
| smc | 228 |
| scalper | 122 |
| xauusd | 88 |
| metatrader | 82 |
| mql5 | 55 |

Search bucket (10/min, shared with siblings) exhausted mid-batch on first run — retried after ~60s reset. 67 repos cloned (2 batches), ~46% clone→prospect yield.

## Prospects (31 net-new, IDs 270045014–270045044)

| Name | Email | Repo |
|------|-------|------|
| Oleksii Altukhov | altuhov9469@gmail.com | hmmn-dev/Portfolio-Risk-Robustness-Monitor |
| Alyan Shahid | alyanshahidsdk@gmail.com | robindevelops/btc-forex-gold-silver-price-predictor |
| Anshul Sohal | anshulsohal@gmail.com | anshulsohal2095/LTP-Scalper |
| Binh Lam | binhlam102201@gmail.com | Rien2net/VPS-MQL5 |
| Gabriel Rockson | dev@gabrielrockson.com | Gabriel-Rockson/mt5-gateway (+ yeboah326 alt) |
| Edison Quinones | edisonq@gmail.com | edisonq/Golden-Structure-V1 |
| Michael Egbeneye | egbeneyemichaelo@gmail.com | Mikeyaruto/MT5-Copier |
| Favour Daniel | favourdan027@gmail.com | ainzkoji/cosmicforge-bot |
| Guilherme Nunes | guilherme.augd@gmail.com | guidonunes/python_langchain |
| Hamed Nasrollahi | hamed.nasrollahi@yahoo.com | hamed-nasrollahi/HxTradeHelper |
| Oytun Onal | hoytinsan@gmail.com | OytunOnal/hodeFX |
| Iván Lahuerta | ilahuerta.developer@gmail.com | ilahuerta-IA/tradingsystem |
| Ismet Celenler | ismetcan_celen@hotmail.com | ismetcelenler/LSTM-Sentiment-Forex-Bot |
| Mahdi Mohseni Ama | mahdi.mohseni.ama@gmail.com | mahdimohseniama-bot/CryptoAITrader |
| Mahdi Rasoulian | mah.rasoli@gmail.com | MahdiRasoulian/NDS-Flow-Scalper-Bot |
| Can Odacioglu | m.canodacioglu@gmail.com | serpesarar/forexsai |
| Mehdi Jahani Zengir | mehdi.jahani.zengir@gmail.com | mehdi-jahani/ichimoku-strategy-finder |
| Miller Petit Rojas | millerpetitrojas@gmail.com | Miller-Petit-Dev/LIA-Quantitative-Execution-Framework |
| Muhammad Caesar Rifqi | muhammadcaesarrifqi@gmail.com | itzcaesar/midas-bot |
| Naiden Petrov | naiden.petrov.31.12.00@gmail.com | naidenpetrov00/MQL-RelayExecutor |
| Nhat Phong Do | nhatphongdo@gmail.com | nhatphongdo/metatrader |
| Ronald Orozco Daza | ronaldorozcodaza@gmail.com + orozcodazaronald@gmail.com | ronadoro/ia-generadora-de-eas |
| Raf Plamadeala | raf.plamadeala@gmail.com | rafa9-labs/thesisproj |
| Rusty Eddy | rusty@rustyeddy.com | rustyeddy/trader-first-try |
| Simon Karuga Njoroge | simonkaruganjoroge@gmail.com | simonkaruga/xauusd_bot |
| Denis Kislitsyn | sournk@gmail.com | sournk/UniBreakout-MT5-Bot |
| Thanh Truong | thanhtruong27701@gmail.com | bluezdot/MQL5 |
| Usama Tahir | usamatahir7866@gmail.com | Usamatahir23/trading_journal |
| Wesley Zilva | wesley.zilva@gmail.com | wesleyzilva/RepoRobos |
| Tolik Zakharchenko | zakharchenko.tolik@list.ru | Z4nand/mt5_trading_bot |
| Zulqairnain Haider | zulqairnainhaider01@gmail.com | zulqairnainhaider01-arch/Xauusd |

## Key patterns
- **Turkish -ler suffix drop**: handle "ismetcelenler" vs email "ismetcan_celen" — same root "celen", keep (not a mismatch).
- **Handle-only + name-bearing email**: "serpesarar"→"m.canodacioglu"→Can Odacioglu (insertable).
- **Users API for handle-only names**: "itzcaesar"→"Muhammad Caesar Rifqi" (Telkom University).
- **Two-email same person**: Ronald Orozco Daza (ronaldorozcodaza + orozcodazaronald) — DO-block name-dedup handles both, both emails insert.
- **Vietnamese surname-last**: nhatphongdo→Nhat Phong Do, thanhtruong→Thanh Truong, binhlam→Binh Lam.

## Dupe
- Genesis Diaz (genesis.diaz@jmc.edu.ph) — already in DB, skipped.

## Next untapped
- **2025 tails** via `created:<2026-01-01` — all 2026 monthly windows (Jan–Jul) now mined.
