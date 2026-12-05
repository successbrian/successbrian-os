# Sep 19 HN + GitHub Hybrid Cycle — Session Detail

## Context
All 4 social sources (Reddit, Twitter, YouTube) + GitHub API rate-limited. Pivoted to HN Algolia Show HN search → GitHub repo clone → git log email extraction.

## HN Algolia Queries That Found Net-New
- `options trading tool` → found jansonlau (PutHouse), codenameaustin (optionstradingtoolbox.com), yx_wang (OptionIncome), tchantchov (PremiumFlow), optioneer (org)
- `covered call HN` → found brcmthrowaway, andrenorman (paper trading)
- `options portfolio tracker` → confirmed jansonlau, optioneer
- `wheel strategy HN` → confirmed tchantchov PremiumFlow wheel strategy tracker

## Net-New Prospects Found
| Name | Email | Source | HN Story |
|------|-------|--------|----------|
| Janson Lau | jansolau@gmail.com | jansonlau/atlas | PutHouse – AI Options Trader |
| Senthil Kumaran | orsenthil@gmail.com | orsenthil/senthil.learntosolveit.com | Options Trading Guide |
| Prateek Porwal | pratporetw@gmail.com | pratporetw/trool | HN options tool |
| Fabio Baruffa | fbaru.dev@gmail.com | fbaru-dev/wheel-strategy-toolkit | HN wheel strategy |
| Mihai Bunea | mihai.bunea.domsa@gmail.com | aquarians/Public (MichaelRo) | HN Options Quant Risk |

## Key Techniques Verified This Cycle
1. HN Algolia Show HN search → GitHub clone → git log is a viable fallback when all social sources are dead
2. Personal site repos (orsenthil.learntosolveit.com) contain real personal emails vs. work emails in project repos
3. When GitHub profile has email=null, clone ALL repos — different repos have different commit authors/emails
4. ILIKE queries on people.people (3.9K+ rows) consistently timeout — use email-based exact match lookups
