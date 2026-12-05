# Options Trading — GitHub Repo Harvest Results (Aug 7, 2026)

## Harvested Repos with Verified Emails

| Repo | Stars | Email Found | Prospect | DB ID |
|------|-------|-------------|----------|-------|
| jasonbuildit/Trade-bot | 0 | jasonbuildit@gmail.com | Jason BuildIT | 234957528 |
| janetye/wheel | 2 | janetjye@gmail.com | Janet Ye | 234957529 |
| denerlich/WOTS | 0 | erlich.denis@gmail.com | Denis Erlich | 234957530 |
| zrack/gex-terminal | 0 | szeitner@gmail.com | Scott Zeitner | 234957531 |
| Thejesh-k463/VYUHA-LOG | 0 | thejesh463.git@gmail.com | Thejesh K | 234957532 |
| r-brown/GammaLedger | 0 | ready.brown@hotmail.de | R Brown | 234957533 |
| QuantConnect/Lean | 21K | jdabreu25@gmail.com | Jhonathan Abreu | 234957534 |
| GeorgeManavazian/options-trading-bot | 0 | george.manavazian@gmail.com | George Manavazian | (Aug 6) |
| TekMage/paper-trading | 1 | tekmage@gmail.com | TekMage | 234957535 |
| alpacahq/options-wheel | 127 | simon.turkel@alpaca.markets | Simon Turkel (corp) | (skipped) |

## Skipped Repos (No Personal Emails)

- ShayantoDutta/alpaca-wheel-bot — only noreply.github.com
- MikeK968/Investing-My-Way — only noreply.github.com
- FrankT990/ALPACA_WHEEL_ATB_PUBLIC — only noreply.github.com
- FrankT990/Alpaca_ATB — only noreply.github.com
- CryptoGnome/WheelForge — fork of alpacahq, same corp emails
- AlexLiu0130/ibkr-options-assistant — fake email (alex@example.com)

## Methodology

1. GitHub API search for repos tagged "options-trading" or matching "wheel strategy options python"
2. `git clone --depth 50` (typical) or `--depth 100` (larger repos)
3. `git log --all --format='%an <%ae>' | sort -u` then filter out noreply.github.com, bots, fake emails
4. Cross-reference email against existing people.emails to avoid duplicates
5. DO block insert into people.people with `nextval('people.people_id_seq')` for explicit IDs

## Proven Search Queries

```bash
curl -s "https://api.github.com/search/repositories?q=options+wheel+strategy+trading+language:python&sort=stars&per_page=10"
curl -s "https://api.github.com/search/repositories?q=topic:options-trading&sort=updated&per_page=10"
curl -s "https://api.github.com/search/repositories?q=options+trading+thetagang+wheel+strategy&sort=updated&per_page=10"
```

## ⚠️ DuckDuckGo/SearXNG Confirmed Dead

10+ web_search queries for options trading educators/bloggers returned zero usable results — only Investopedia, Wikipedia, and Logitech mouse software. GitHub clone is the ONLY reliable source for this niche.
