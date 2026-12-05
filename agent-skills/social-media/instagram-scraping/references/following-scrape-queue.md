# Instagram Following/Followers Scrape Queue

After @sipology followers are fully scraped (18K), proceed to the following accounts in order.
Each gets the same treatment: 1 req/5 sec, write to oliabo_leads with source='instagram_<account>_follower'.

| Order | Account | Handle | Notes |
|-------|---------|--------|-------|
| 1 | Sipology | @sipology | 18K followers. Top priority — account could close anytime. |
| 2 | Troy Dooley | @troydooley | MLM personality. High-value audience. |
| 3 | Ray Higdon | @rayhigdon | MLM speaker/trainer. Followers are MLM-adjacent. |
| 4 | Eric Worre | @ericworre | Network marketing pro. High-quality leads. |
| 5 | Anik Singal | @aniksingal | Digital marketing. Business-focused audience. |

## Accounts Ready

| Username | Password | Status |
|----------|----------|--------|
| nodeameghan | bL$23239094!1971 | Primary. Cooldown 24-72h from last attempt |
| node0meghan | giW8cSn13-_R26p | Fresh account, same IP cooldown |

## When Cooldown Clears

1. `python3 /home/successbrian/.hermes/profiles/altair/scripts/sipology_scraper.py nodeameghan`
2. Let run ~25 hours for full 18K
3. If nodeameghan gets rate-limited, switch to node0meghan
4. Never exceed 1 req/5 sec (12/min)
