# Sep 21, 2026 — Fresh Keyword Repo Search Cycle

## Key Finding
The Sep 19 "complete exhaustion" declaration (173+ repos, 0 net-new) was **repo-collection-specific, not community-wide**. Fresh keyword searches on GitHub repo search surfaced NEW small options-specific repos with net-new prospects, even after the existing collection was fully saturated. The exhaustion protocol must be understood as applying to the repos already harvested, not to the entire options trading community.

## Fresh Keywords That Yielded Net-New
- `wheel strategy python`
- `covered call automation`
- `options screener`
- `cash secured puts options`
- `iron condor options`
- `option trading bot`

## Net-New Prospects Found (5)
| Name | Email | Source Repo | Notes |
|------|-------|-------------|-------|
| Kathrin Dentler | kathrin@dentler.org | theoptionlab/theoptionlab | Personal domain email, verified net-new |
| Ryan Flatley | rflatley2@huskers.unl.edu | rflatley441/WheelTrader | .edu email (University of Nebraska), verified net-new |
| Peter Agalaikov | peter.agalakov@siemens.com | hemangbhavasar/option_rev_iron_condor | Corporate email (Siemens), verified net-new |
| rustaunicorn22 (handle) | rustaunicorn22@gmail.com | silentledger/wheel-screener_v2 | Name unresolved — git author is handle only; real name needs browser profile lookup |
| Peter Ak | pioter26@hotmail.com | hemangbhavasar/option_rev_iron_condor | Personal email, verified net-new |

## Repos Cloned This Cycle (30)
fbaru-dev/wheel-strategy-toolkit, ShayantoDutta/alpaca-wheel-bot, sammydyx/quant-wheel-strategy-backtest, 06prasadg/wheel-strategy-screener, pattertj/LoopTrader, hackingthemarkets/tradingview-tdameritrade-option-bot, lds051332/OptionTradingAgent, m756615/10delta_strat, theoptionlab/theoptionlab, tfrmma/options-volatility-trading-strats, rflatley441/WheelTrader, abraam-sant/wheel-strategy-journal, tdander26/sofi-wheel-dashboard, raynergoh/Wheel-Lab, AlexLiu0130/ibkr-options-assistant, Marfusios/premium-tracker, CryptoGnome/WheelForge, Choochera/Weekly-Winner, keng-hwee/WheelR, pony0278/StockOptions-Wheel-Strategy-Calculate, wheelieinvestor/wheelhouse-premium-seller, silentledger/wheel-screener_v2, MZunurainTahir/aegis, hemangbhavasar/option_rev_iron_condor, joaquinbejar/IronCondor, technet365/TastyScanner-MCP-Server, tfrmma/options-vrp-harvester, rtstock/fridaycondor, liuxie066/options-monitor, alangshur/put-options-scanner

## DB Write Pattern That Worked
When `currval('people_people_id_seq')` returns `permission denied for sequence people_people_id_seq`, do NOT use the sequence. Instead, insert the person with `RETURNING id`, then use a subquery to resolve the person_id for the email insert:

```sql
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Fn','Ln','options-scout',ARRAY['options_trading'],'new')
RETURNING id;

INSERT INTO people.emails (person_id,email,source)
VALUES ((SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1),'email@example.com','options-scout')
ON CONFLICT DO NOTHING;
```

This subquery pattern avoids sequence permission issues entirely and is cron-safe. Verified working: 5 prospects inserted with both person and email rows confirmed via JOIN.

## Conclusion
Fresh keyword searches on GitHub repo search remain a viable net-new source even after the "complete exhaustion" of the existing repo collection. When the collection is saturated, rotate to completely new keywords and search for NEW small repos rather than re-cloning existing ones. The exhaustion protocol should be applied per-repo-collection, not as a community-wide stop condition.
