# GitHub Candidates Source — Forex Scout (Sep 16 2026)

## When to Use
When Show HN yields 0 net-new prospects AND Podcast RSS yields only role/business emails, scan GitHub repos for individual trader/developer emails.

## Source
SearXNG search: `term=forex&tags=show_hn&hitsPerPage=50` yields 500+ GitHub candidates across 14+ terms (forex, mt5, xauusd, gold, scalping, smc, mql5, price-action, trading-bot, etc.).

## Data Location
- Candidate list: `/home/successbrian/forex_run*/candidates.json`
- Clone results with extracted emails: `/home/successbrian/forex_run*/clone_results.json`
- Format: `"authors": ["Name|email@domain.com"]`

## Quality Filter
1. `authors` field non-empty
2. Email domain NOT `users.noreply.github.com` (bot)
3. NOT local domain (e.g., `@Ecos-MacBook-Air.local`)
4. Name has 2+ tokens
5. NOT already in DB with source='forex-scout'

## Verified Working Emails (Sep 16)
Kasule Johnpaul | jkasule174@gmail.com | johnp643/gold-sr-breakout-ea
Sudhakar Badugu | sudhakar.badugu@gmail.com | notcelsius/trading-rag-mentor
Sankalp Misal | sankalpmisal007@gmail.com | SM71234/MT5_Monitor
Waleed Sagher | waleedsagher@gmail.com | WaleedSagher/Trading_journal
artbert | pdb21w@gmail.com | artbert/metatrader5_tickchart
uncleben95 | uncleben95@gmail.com | uncleben95/SnR-XAUUSD
ruspian | ruspianntb@gmail.com | ruspian/mt5-dashboard
Lin13423 | forexlin254@gmail.com | Lin13423/Forexlin254
fbolivar | fbolivarb@gmail.com | fbolivar/mt5
Sergei V. | sviktorov@yahoo.com | servik01/MQL5-bot-sweep-1h

## Insertion Pattern ($PID variable, NOT literal ID)
PID=$(psql ... -t -A -c "SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' AND source='forex-scout' ORDER BY id DESC LIMIT 1;")
psql ... -c "INSERT INTO people.emails (person_id,email,source) VALUES (\$PID,'e','forex-scout') ON CONFLICT DO NOTHING;"

## Pitfall
Python subprocess.run(cmd, shell=True) does NOT expand $PID. Use shell script or bash -c.