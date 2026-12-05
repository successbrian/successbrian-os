# Forex Scout Session — Aug 11, 2026 (forex topic page 3)

## Summary
- Strategy: Browser-scraped `github.com/topics/forex?page=3` for repos NOT in the 64-repo catalog
- 8 repos tested, 6 yielded personal emails (2 were single-contributor or org-only)
- 9 new prospects found, 10 emails inserted (1 person had 2 emails)
- DB IDs: 234982826–234982834
- 64 repos cataloged → now 70

## Repos Tested

### Productive
| Repo | Stars | Language | Yield | Notes |
|------|-------|----------|-------|-------|
| `unageanu/jiji2` | 249 | Ruby | 1 email | Only 1 contributor (Masaya Yamauchi) — single-author repo |
| `IDouble/Market-Overview-Indexes-Forex-Metals-Crypto` | 244 | HTML | 1 email | Alpay Yildirim (sole dev), ImgBotApp skipped |
| `cove9988/TradingGym` | 223 | Jupyter Notebook | 3 emails | Paul Guo (2 emails) + Ben Zhang |
| `slowfound/metatrader5-quant-server-python` | 216 | Python | 1 email | Amirhossein Mohammadi (sole dev) |
| `noootown/Forex-DQN` | 213 | Python | 1 email | Hung-I Chiu (sole dev) |
| `carlos8f/bot18` | 204 | HTML | 2 emails | Carlos Rodriguez + Daniel Ruf |
| `StephanAkkerman/fintwit-bot` | 159 | Python | 1 email | Stephan Akkerman (sole dev) |

### Already Cataloged (skipped)
| Repo | Stars | Reason |
|------|-------|--------|
| `ogunjobiFX/MT4-MT5-Forex-Signal-Copier-Telegram-Bot` | 246 | Tier 4 — archived, empty clone |
| `EA31337/EA31337-Libre` | 242 | Tier 7 — empty clone |
| `harveybc/gym-fx` | 209 | Tier 5 — 2 emails already |
| `Joaopeuko/Mql5-Python-Integration` | 208 | Tier 6 — 1 email already |
| `EarnForex/MarketProfile` | 196 | Tier 8 — handles only |
| `nefijpalide-droid/Forex-Alpha-Scalper-MT5-MT4` | 165 | Tier 6 — HTML-only, empty clone |
| `ejtraderLabs/Metatrader5-Docker` | 163 | Tier 6 — 1 email already |
| `matthewkastor/Metatrader` | 161 | Tier 8 — 1 email already |
| `ajayprabhuraj/institutional-orderflow-mt5` | 155 | Tier 6 — HTML-only, empty clone |

### Tested, No Usable Leads
| Repo | Stars | Reason |
|------|-------|--------|
| `jiowcl/MQL-CopyTrade` | 195 | Single contributor "Jiowcl" — handle name only, cannot parse first+last. Email: jiowcl@gmail.com |

## Prospects Inserted (9 people, 10 emails)

| ID | Name | Email | Repo |
|----|------|-------|------|
| 234982826 | Masaya Yamauchi | masaya.yamauchi@gmail.com | unageanu/jiji2 |
| 234982827 | Alpay Yildirim | alpaypython@gmail.com | IDouble/Market-Overview |
| 234982828 | Paul Guo | cove9988@gmail.com, paul.guo@iag.com.au | cove9988/TradingGym |
| 234982829 | Ben Zhang | ben10_zhang@hotmail.com | cove9988/TradingGym |
| 234982830 | Amirhossein Mohammadi | accretence@outlook.com | slowfound/metatrader5-quant-server |
| 234982831 | Hung-I Chiu | i314i@yahoo.com.tw | noootown/Forex-DQN |
| 234982832 | Stephan Akkerman | stephan.akkerman@gmail.com | StephanAkkerman/fintwit-bot |
| 234982833 | Carlos Rodriguez | carlos8f@me.com | carlos8f/bot18 |
| 234982834 | Daniel Ruf | daniel@daniel-ruf.de | carlos8f/bot18 |

## Key Insights

1. **Page 3 yield dropped predictably** — 9 prospects from 8 repos vs 15 from 8 on page 2. Stars range 159-249 vs 500-1000 on page 2.
2. **Single-contributor repos dominate page 3** — 5 of 8 productive repos had only 1 contributor. The multi-contributor repos (cove9988, carlos8f) produced best yield.
3. **10 of 20 repos on page 3 were already cataloged** — high overlap with Tier 4-8 repos from earlier topic (metatrader5, mql4, mql5) and forex topic pages 1-2.
4. **jiowcl/MQL-CopyTrade** — 195 stars, active MQL4 project, but only one contributor with handle name. Could be worth checking back later if more contributors join.
5. **70 repos now cataloged** — approaching exhaustion on the forex topic. Page 4 (stars <150) likely all single-contributor or empty template repos.

## Next Cycle Strategy
- `github.com/topics/forex?page=4` — lower priority, expect many empty/low-yield repos
- `github.com/topics/forex-trading-bot` — check if this topic exists (may have unique repos)
- `github.com/topics/mt5` — shorter topic name might have different repos than metatrader5
- Deepen depth on ta4j/ta4j (2.5k stars, only got 1 at depth 50)
- **Cross-scout opportunity:** Several contributors (Stephan Akkerman, Daniel Ruf, Carlos Rodriguez) have commits in multiple adjacent niches — could cross-pollinate with options-scout and crypto-scout
