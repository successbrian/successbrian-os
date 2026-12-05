# Sep 17, 2026 Crypto Scout Session

## Context
GitHub API had 28/60 core calls, 8/10 search calls remaining. No GITHUB_TOKEN (401 risk). Reddit (403), Twitter (401), YouTube (saturated) all confirmed dead. Primary method: git clone + git log extraction.

## Method
- **API search**: 5 `created:>2026-08-01` queries → only 4 fresh repos (all small, <40★, mostly scam-contaminated)
- **Clone approach**: 9 proven repos at depth 50 with `--filter=blob:none --no-checkout` → 265 raw contacts
- **Dedup**: 2818 existing emails in DB → 251 unique → 58 net-new → 48 rejected (single-name/handle) → 10 passed quality → 9 inserted → 3 garbage deleted → **7 final quality leads**

## Results
| ID | Name | Email | Status |
|---|---|---|---|
| 290641128 | Georgios Konstantopoulos | me@gakonst.com | enriched |
| 290641129 | Ivan Vergiliev | ivan.vergiliev@gmail.com | enriched |
| 290641130 | Ian Lapham | ian@uniswap.org | enriched |
| 290641131 | Mark Toda | toda.mark@gmail.com | enriched |
| 290641132 | Sayed Nabhan | nabhan@bugqore.com | new |
| 290641140 | NW Calabrese | nw.calabrese@gmail.com | enriched |
| 290641141 | Simon Yao | simon.yao@bitlayer.ltd | enriched |

## Key Findings
- **Fresh-repo API search at saturation**: Only 4 repos from 5 queries. Not worth the API budget when the clone pool already covers the niche. Skip API search when >2500 people already in DB for the source.
- **Email local-part derivation recovered 2 leads**: NW Calabrese (from `nw.calabrese@gmail.com`) and Simon Yao (from `simon.yao@bitlayer.ltd`). Applied to single-word git authors who would otherwise be rejected.
- **`.github` domain suffix is GARBAGE for name derivation**: `shaavan.github@gmail.com` → "Shaavan Github". Quality gate: REJECT when email domain is `.github.com`, `.gitlab.com`, `.bitbucket.org`, `.github.io`.
- **DB conversion rate**: 58 net-new → 7 quality inserts (12.1%). Typical for saturated crypto niche at 3000+ people.
- **Enrichment pipeline fast**: 6/7 leads enriched within minutes of insert.
- **Scam filter caught 3 garbage inserts**: "Bitcoin Hodler", "Eval EXEC", "Iktok Security Labs" — company names/pseudonyms used as git author names. Deleted via FK cascade (tasks → emails → people).

## Repos Cloned
bitcoin/bitcoin, ethereum/go-ethereum, ethereum/web3.py, Uniswap/v3-subgraph, aave/aave-v3-core, jgarzik/cpuminer, oleganza/CoreBitcoin, rotki/rotki, trezor/trezor-firmware