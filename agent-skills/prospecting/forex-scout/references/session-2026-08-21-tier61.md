# Forex Scout — Tier 61 (Aug 21, 2026 cron, ~07:48 UTC)

**Window:** `created:>2026-08-20`. First run of the Aug 21 day (after Tier 60 ~11:35 UTC Aug 20 — ~20h gap).

## Result

10 prospects, IDs 245368662–245368671. All 10 emails passed the LOWER-indexed dedup pre-check (all NEW).

| Repo | Prospect | Email | Signal |
|------|----------|-------|--------|
| vishav-11/WebixleForex | Vishav Mahala | vishavmahala005@gmail.com | git name explicit; forex |
| Elyounesinho/XAUUSD_AIRoom_Git | Younes Berehizadeh | berehizadeh.younes@gmail.com | XAUUSD multi-agent MT5 AI (Persian surname.firstname) |
| KyKay47/XAU-Precision-Vol-1 | Seth Tshabalala | tshabalalaseth17@gmail.com | XAU precision (surname.given.birthyear) |
| mauryasarita661-cmyk/liquidity-trading-dashboard | Sarita Maurya | mauryasarita661@gmail.com | liquidity trading dashboard (surname.given) |
| lapahuamankledybert-rgb/Repository-name-EURUSD-LIQUIDITY | Kledybert Lapa Huaman | lapahuamankledybert@gmail.com | EURUSD liquidity (Peruvian given+paternal+maternal) |
| SrunLyheang/gold-dashboard | Lyheang Srun | srunlyheangtheapple@gmail.com | XAU/USD gold trader (Cambodian; "1 Damleung gold position" P&L dashboard) |
| thodinh/mt5-backtest | Tho Dinh | tho.dinh@inno.ai.vn | MT5 strategy-tester backtests (corporate .vn email — flag) |
| FourtyTwo-ltd/trading-bot | Kene Okonjo | keneokonjo44@gmail.com | 3-strategy bot; git name "Claude Code" (AI) but email authoritative |
| kanelodipholo97-code/mt5-journal | Kanelo Dipholo | kanelodipholo97@gmail.com | MT5 journal (Sotho given+surname+97) |
| aliceleismannescola-cell/Xauusd | Alice Leismann | aliceleismannescola@gmail.com | "Robô do xauusd monitoramento" (Brazilian; "escola"=school suffix) |

## Terms run (window created:>2026-08-20)

Batch: forex, mt5, xauusd, metatrader, trading-bot, xau, gold, smc, scalping, liquidity, smart-money, prop-firm, forex-trading, gold-bot, mt4.

**Productive:** forex (7), gold (28 relevant but ~90% noise), liquidity (8), xau (5), trading-bot (4), smc (4), mt5 (4), scalping (2), xauusd (3), metatrader (1), smart-money (1).
**DEAD (0 this window):** prop-firm, forex-trading, gold-bot, mt4. (`prop-firm` hyphenated fresh-window 0; `forex-trading`/`gold-bot`/`mt4` re-dead this window.)

## Dry holes / skips

| Repo/User | Reason |
|-----------|--------|
| schneidermichael297/xauofl | handle "schneidermichael" vs email `yanjieqing104378@outlook.com` — mismatch + Chinese phone burner |
| thesarpandjiux/xausignal | "Thesar Pandji O" real-looking name but email `kilo@example.com` (fake) + profile name "Cilouxe" mismatch |
| Arashzew/Forex, aibusinesssolution2026/algotrader-forex, juliobarrios07/trading_bot, bless25min/GoldRush, m5amis-rgb/SMC-SURGICAL-ROTA, KJ-Okonjo/trading-bot | 0 commits (empty repos) |
| LuvMyGucci/forex-scanner, gallantichi/Ichimoku, Alpseruem/liquidity_ablation | noreply only; gallantichi = "Gallant" single name (Founder of Gallant Ichimoku, Telegram only, no email) |
| drlabradoor/forexguesser | "Dr.Labradoor" joke name (Doctor of Do Nothing Sciences) |
| tanakaakiosan/forex-sentiment | handle "tanakaakiosan" (=Tanaka Akio-san) vs email "tanakaakikomql4" (=Akiko) — Akio/Akiko gender conflict, no profile name |
| lucz2022 (claude_check, MT5_SERVER) | handle-only; emails zlu1000@gmail.com + vlu2020@outlook.com MISMATCH (two different initials) |
| dhikduk01/bot-xauusd | "dhikduk" unparseable handle |
| pabloescbr777-jpg/Zynaro-ai | "pabloescbr777" = Pablo Escobar pseudonym |
| Strauss791/Bot-trading-gold | "levistrauss215" = Levi Strauss brand-name pseudonym |
| Suman8055/gold-macro-desk | handle "Suman" vs email "bssrao.805" (B.S.S. Rao) mismatch |
| NALllyd/GoldApp | "naserdrv1996" unparseable ("drv" unclear), GoldApp ambiguous forex-vs-app |
| Arpan01574/Multi-Session-Liquidity-Indicator | profile "Arpan Pethkar" vs email "arpanpatil01574" (Patil) — surname mismatch |
| 813768906-cyber/xauat-schedule-preview | "xauat 课程表" = Xi'an Univ of Arch & Tech class schedule, NOT forex |
| gold-term noise | Roblox MMO, MODX gold-price extra, jewelry, thesis, SMC fan-control (lizhaobomb/MacKit) |

## Name inference patterns (new this tier)

- `berehizadeh.younes@gmail.com` → "Younes Berehizadeh" (Persian surname.firstname reversed).
- `tshabalalaseth17@gmail.com` → "Seth Tshabalala" (Zulu surname.given.birthyear).
- `lapahuamankledybert@gmail.com` → "Kledybert Lapa Huaman" (Peruvian given+paternal+maternal surname).
- `srunlyheangtheapple@gmail.com` → "Lyheang Srun" (Cambodian surname+given+"theapple" junk suffix; profile name "Lyheang" confirms).
- `mauryasarita661@gmail.com` → "Sarita Maurya" (Indian surname.given).
- `kanelodipholo97@gmail.com` → "Kanelo Dipholo" (Sotho given+surname+97).
- `aliceleismannescola@gmail.com` → "Alice Leismann" (Brazilian; "escola"=school suffix appended to name).
- `keneokonjo44@gmail.com` → "Kene Okonjo" (Nigerian; git name was "Claude Code" AI — email local-part authoritative).

## Notes for next run

- ~20h gap since Tier 60 produced a rich fresh window — canonical `forex`/`mt5`/`xauusd` re-run all yielded NEW repos.
- **`gold` bare term is ~90% noise** despite 28 "relevant" hits — the NEG filter (jewelry|roblox|modx|thesis) still misses most. Only 2 of 28 gold hits were real traders (SrunLyheang, Suman8055). Consider narrowing `gold` to compound terms or dropping it.
- **"Claude Code" AI git-name with personal email** is now a recurring pattern — treat the email local-part as authoritative (same rule as qwen.ai commits), but ONLY when the email is a personal gmail (not noreply/bot).
- `xauat` is a Chinese university abbreviation (西安建筑科技大学) — add to noise filter, it is NOT XAU.
