# Forex Scout Session — Aug 8, 2026 (Round 5 — Broad Discovery)

## Summary
- 19 new repos tested (beyond 21 existing catalog)
- 11 new prospects found with verified emails
- DB IDs: 234963870–234963880
- Key insight: moved beyond the original 21-exhausted catalog to broader GitHub API queries

## New Repos Discovered

### Productive (yielded emails)
| Repo | Stars | Prospect | Email |
|------|-------|----------|-------|
| trentstauff/FXBot | 301 | Trent Stauff | trentstauffuw@gmail.com |
| harveybc/gym-fx | 209 | Harvey Bastidas | harveybc@ingeni-us.com |
| harveybc/gym-fx | 209 | Jeffrey Phung | jjphung@ucsd.edu |
| naimkatiman/tradeclaw | 40 | Naim Katiman | naimkatiman92@gmail.com |
| sklinkert/at | 92 | Simon Klinkert | simon.klinkert@gmail.com |
| freqtrade/freqtrade | 53,050 | Stefano Ariestasia | stefano.ariestasia@gmail.com |
| stefan-jansen/machine-learning-for-trading | 20,327 | Stefan Jansen | stefan@applied-ai.com |
| KamranAliOfficial/forex-ea-mt5-robotic-trading | 28 | Kamran Ali | kamranalideveloper@gmail.com |
| hummingbot/hummingbot | 19,367 | Alex Lau | alexlauwh@gmail.com |
| hummingbot/hummingbot | 19,367 | Federico Cardoso | federico.cardoso.e@gmail.com |
| hummingbot/hummingbot | 19,367 | Chase Voorhees | chase@csvsoftware.com |

### Dry Holes (0 emails or unusable)
- fintechees/Expert-Advisor-Studio (356★) — Fintechee company, admin@ only
- toki-plus/ai-trader-for-mt4 (26★) — handle "Toki" only
- KVignesh122/MT5-SMC-trading-bot (69★) — empty clone
- Opselon/ForexTradingBot (42★) — handle "Capsizer" only
- 3aLaee/xauusd-trading-bot (140★) — handle + 1-char name
- ryu878/MT5-python-bot (46★) — empty clone
- reuniware/CryptoForex-Trader-Framework (31★) — org account
- Cortex-AI-Network/crypto-arbitrage-bot-automated-trading (66★) — empty clone
- igormoondev/forex-meta-trader-trading-bot (24★) — handle only
- Afinnn954/Bot-ForexMT5 (37★) — single name
- Gifted87/TradingBot (39★) — empty clone

## Search Queries Used
1. `forex trading language:python stars:>20 pushed:>2025-01-01 sort:stars`
2. `forex trading language:python stars:>10 pushed:>2025-01-01 sort:updated`
3. `metatrader OR mql5 trading stars:>10 pushed:>2025-01-01 sort:stars`
4. `forex trading bot stars:>15 pushed:>2025-01-01 sort:stars`

## Key Learnings
- Broadening beyond "forex python" to include all trading-related repos (hummingbot, freqtrade, machine-learning-for-trading) yielded high-quality forex-interested devs
- hummingbot (19k stars) was the single best repo — 3 emails from depth-50 clone
- The large repos (freqtrade 53k, hummingbot 19k, ml-for-trading 20k) still have untapped emails at deeper depths
- 40 repos now cataloged total (21 + 19 new)

## Next Run Strategy
- Pivot to MQL5/C++ repos (not Python)
- Try hummingbot deeper clone (--depth 200) for more contributor emails
- Explore github.com/topics/mql5 and github.com/topics/metatrader5
- TradingView author profile scraping (browser-based, untested)
