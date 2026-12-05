# Forex Scout — Session Aug 14, 2026 (Tier 45, cron ~10:14 UTC)

**Method:** BARE single-word GitHub queries, `created:>2026-08-13` (today's window). Re-ran Tier 44's productive terms + fresh untried terms. Added email-prefix name inference for handle-only git authors.

**Prospects found: 6** (DB IDs 236910977–236910980 + 236911318, 236911320)
**Total forex-scout DB: 410 (was 404)**

## Productive Repos

| Repo | Prospect | Email | How |
|------|----------|-------|-----|
| `Shobhitverma9/telegram-trading-bot` | Shobhit Verma | shooffverm@gmail.com | git author real name |
| `jaredmansu/insider-alerts` | Jared Mansukhani | jmansukhani@taylorfarms.com | git author real name |
| `IqraBatoolAbbas/U-DEVS-SMc-PVT-LTD-Intern-Development-Assignment` | Iqra Batool Abbas | a.iqrabatool@gmail.com | git author real name (SMC = forex) |
| `webstriker-lab/forexcast` | Ashwath TT | ashwathtt7@gmail.com | git author real name |
| `Akhzari/deep-reinforcement-learning-forex-trading` | Reza Akhzari | rezaakhzari2018@gmail.com | EMAIL-PREFIX INFERENCE: git name="Akhzari" (handle), email `rezaakhzari2018` → strip digits → "Reza Akhzari" |
| `anaraydinli55/truecurrent-arbitrage-bot` | Anar Aydinli | anaraydinli76@gmail.com | EMAIL-PREFIX INFERENCE: git name="AzAgent" (handle), email `anaraydinli76` → "Anar Aydinli" (Azeri first+last) |

## Key Findings

1. **DB id sequence pitfall is RESOLVED.** `people.people.id` now has `DEFAULT nextval('people.people_id_seq')` — the simple `INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES (...)` works WITHOUT explicit id/NEXTVAL. Verified Aug 14. The old "no default" warning is stale.

2. **Email dedup: `SELECT email FROM people.emails` TIMES OUT** (7.27M rows, 20s+). Use the indexed lower-email point query instead: `SELECT 1 FROM people.emails WHERE lower(email)=lower('...') LIMIT 1` — fast via `idx_emails_lower_email`. Never load the full emails table.

3. **Search rate limit: 10/min unauthenticated.** The initial `curl` test consumes 1 search. After ~8 searches within a minute, GitHub returns 403. Use `time.sleep(7)` between searches, or accept ~8 terms/run. `xauusd-bot`, `forex-robot`, `gold-trader` = 0 repos this window.

4. **git author name is often the HANDLE, not a real name.** ~70% of shallow-clone `%an` values are handles (e.g. `djuraevshaxzod81-code`, `ashtekar-lab`). The real name is in the EMAIL PREFIX. When git name is a single token that matches the owner login, infer first+last from the email prefix (strip digits/separators, camelCase split). This recovered 2 extra prospects this cycle.

5. **Thin morning window confirmed.** Tier 44 (08:00 UTC) already mined most of today's `created:>2026-08-13` repos. 54 unique repos scanned, but ~50% were Tier 44 dry holes or already-cataloged (email-exists skip caught `alexokoji/SMCTrader`). Net NEW = 6.

## Term Yield (created:>2026-08-13, 10:14 UTC run)

| Term | Repos | New |
|------|-------|-----|
| `trading-bot` | 20 | 2 (Shobhitverma, jaredmansu) |
| `smc` | 10 | 1 (IqraBatoolAbbas) |
| `forex` | 14 | 1 (webstriker-lab forexcast) |
| `gold-bot` | 6 | 0 (all Tier 44 dupes) |
| `mt5` | 6 | 0 |
| `forex-signal` | 2 | 0 |
| `gold-signal` | 3 | 0 |
| `mt5-bot` | 2 | 0 (dup/empty) |
| `mql5-ea`, `forex-signals`, `ict-trading`, `forex-news`, `fx-bot` | 1 each | 0 |
| `xauusd-bot`, `forex-robot`, `gold-trader` | 0 | 0 |

## Recoverable-but-skipped (no parseable real name)

- `onlyblackwolf8@gmail.com` → "onlyblackwolf" unparseable
- `PipsNProfit/the-forex-program` → brand, `pipsandprofitsacademy0@` org
- `sunny2517-afk/Bolt_Trader` → "Sunny" single name (svs.sunny2517@), surname <2 chars
- `Albidev1/discord-mt5-bridge` → kuroleader@protonmail, no real name
- `JustNotSec/Forex-News-Scrapper-Custom` → "justnotsec" handle only
- `mishaltr3-hue/mishal_fx_bot` → "mishaltr3" unparseable surname

## Next-Cycle Rotation

Today's window is fully mined (Tier 44 + Tier 45 both hit it). Tomorrow use `created:>2026-08-14`. Productive terms to keep rotating: `trading-bot`, `smc`, `forex`, `gold-bot`, `forex-signal`, `gold-signal`. Add email-prefix name inference to every run — it's worth +2 prospects/cycle.
