# Crypto Scout Cycle — Sep 20, 2026

## Platform Status (Verified Live)
- Reddit r/CryptoCurrency: 403 DEAD
- Reddit r/Bitcoin: 403 DEAD
- Twitter/X: 200 HTML but 0 usable contact emails (DEAD)
- YouTube: SATURATED (~40+ channels prior scraped, 0 net-new)
- GitHub Search API: 60/60 rate limit available
- HN Algolia: 1632 crypto story hits

## Pipeline Used
1. **GitHub Search API** — 5 queries (bitcoin+ethereum+language:go, defi+ethereum+smart contract, lightning+network+bitcoin, ethereum+language:rust, wallet+bitcoin+ethereum) → 14 repos (137★-73798★)
2. **Commit extraction** via commits API → 18 raw candidates → 8 net-new after DB dedup
3. **HN Show HN → GitHub** — 3 HN queries → 43 authors → 1 prospect (Thomas Vilhena) via tcgv

## Results
- **9 unique prospects**, 11 email addresses
- 5 in `new` status, 4 already `enriched` by pipeline
- DB IDs: 290789703–290789710, 290789749

### Prospect List
| ID | Name | Email | Source |
|------|------|-------|--------|
| 290789703 | Aron Park | arondev1007@gmail.com | unionlabs/union |
| 290789704 | Chaz Leong | cleong14@gmail.com | Zheaoli/awesome-coins |
| 290789705 | Thomas O'Brien | tbobrien612@gmail.com | Zheaoli/awesome-coins |
| 290789706 | Buğra İşgüzar | biisguzar@gmail.com | Zheaoli/awesome-coins |
| 290789707 | Projjol Banerji | probaner23@gmail.com | Zheaoli/awesome-coins |
| 290789708 | Petros Demetrakopoulos | psdeme@hotmail.com | yjjnls/awesome-blockchain |
| 290789709 | Antonio Salazar Cardozo | antonio@thesis.co | tahowallet/extension |
| 290789710 | dandingkeji Top | dandingkeji.top@gmail.com | SunWeb3Sec/DeFiVulnLabs |
| 290789749 | Thomas Vilhena | thomas.vilhena@gmail.com + outlook.com | HN: tcgv → GitHub |

## Issue: Duplicate Insert (Thomas Vilhena)
- HN author tcgv had multiple commits with same emails → 5 person rows inserted for 1 person
- Fixed via FK-safe merge: kept canonical id 290789749, reassigned 2 unique emails, deleted 4 duplicate person rows
- **Lesson**: HN pipeline MUST dedup in-memory before inserting (see SKILL.md pitfall)

## Repos Mined (GitHub Search API)
unionlabs/union (73.8K★), foundry-rs/foundry (10.6K★), lightningnetwork/lnd (8.2K★), datahaven-xyz/datahaven (7.9K★), cointop-sh/cointop (4.4K★), Zheaoli/awesome-coins (4.1K★), yjjnls/awesome-blockchain (3.6K★), trustwallet/wallet-core (3.6K★), tahowallet/extension (3.2K★), ElementsProject/lightning (3.1K★), lnbook/lnbook (3.0K★), SunWeb3Sec/DeFiVulnLabs (2.0K★), frankiefab100/Blockchain-Development-Resources (1.6K★), banbox/banbot (681★)

## Key Takeaway
GitHub Search API + HN Show HN founder→GitHub pipeline remains the highest-yield crypto prospecting path when social platforms are dead. HN founder emails via `search/commits?q=author:{handle}` produced 1 quality prospect from 43 checked (2.3% hit rate).