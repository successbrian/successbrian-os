# HN Options Discovery — Sep 18 2026

## HN Algolia Story Search Queries (options vertical)

All queries run against https://hn.algolia.com/api/v1/search with tags=story and numericFilters=created_at_i>1700000000.

| Query | Results | Yield |
|-------|---------|-------|
| options trading | 10 Show HN stories | 7 unique HN authors, 5 GitHub commit email resolutions |
| covered calls wheel | 3 Show HN stories | PremiumFlow (wheel tracker), OptionIncome (auto tracker), covered call automation |
| options screener tool | 10 stories | Mixed — mostly news/educational; 1 Show HN |
| options trading broker platform | 10 stories | Mostly news; 2 Show HN |
| quant trading algo | 10 stories | Adjacent; some options crossover |

Key insight: Vertical-specific queries (options trading, covered calls, wheel) outperform generic "show hn founder" for finding options tool builders. Compound strategy queries surface founders building for those specific strategies.

## GitHub Search/Commits Resolution Rate

11 HN authors checked. 5/11 (45%) resolved via GitHub search/commits?q=author:{username}.

Resolution patterns:
- HN usernames matching GitHub usernames get 45% resolution rate
- 422 on GitHub search/commits = query format issue, NOT rate limit
- 7s+ sleep between GitHub API calls prevents 403s

## Website Probing Results (cron-safe via urllib.request)

| URL | Email Found |
|-----|-------------|
| autotradelab.com | vinzenz@autotradelab.com, info@autotradelab.com, jan@autotradelab.com |
| revise.io | hello@revise.io |
| optioncurves.com | (none) |
| gionn.net | (none) |
| ivtrades.com | (none) |

Pattern: Personal/founder websites yield emails more often than product websites. Check /about and /contact pages.

## Prospect Summary (10 total)

All 10 inserted into people.people (IDs 290721769-290721778) and people.emails. All status=enriched.

HN Author | Name | Email | Source | Project
MichaelRo | Michael Roytman | michroyt@gmail.com | GitHub commit | Options Quant Software
gionn | Giovanni Toraldo | me@gionn.net | GitHub commit | LLM Options Experiment
Manojbhat09 | Manoj | manojbhat09@gmail.com | GitHub commit | OptionScope (Robinhood analytics)
artursapek | Artur Sapek | me@artur.co | HN about field | P&L Visualizer (optioncurves.com)
orsenthil | Senthil Kumaran | orsenthil@gmail.com | GitHub commit | Options Guide (learntosolveit.com)
jansonlau | Janson Lau | jansonla@usc.edu | GitHub commit | PutHouse + Covered Calls
lockdown22 | Bishal Kharal | bishalkharal13@gmail.com | GitHub commit | MesoSim (DSL for Options)
andrenorman | Andre Norman | andrenorman1@gmail.com | GitHub commit | Paper Trading Simulator
dogoo | Andreas Distler | andreasdistler@gmx.net | GitHub commit | Open-source Market Screener
vinzenzu | Vinzenz | vinzenz@autotradelab.com | Website probe | AI Trading (autotradelab.com)