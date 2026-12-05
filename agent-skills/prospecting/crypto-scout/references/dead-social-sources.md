# Dead Social-Media Sources (Last verified: Aug 28, 2026)

**Reddit, Twitter, and YouTube are all confirmed inaccessible for programmatic crypto lead extraction as of Aug 28, 2026. Skip them entirely; default to GitHub commit harvesting.**

## Reddit — CONFIRMED BLOCKED
- `old.reddit.com/r/<sub>.json` returns login-wall HTML (\"Welcome to Reddit\") with no posts.
- `new.reddit.com` is JS-rendered; OAuth endpoints return HTML.
- Tested: r/CryptoCurrency, r/Bitcoin (cycle102, Aug 27 2026).
- Result: zero useful data; 100% login wall.
- 3 consecutive cycles (Aug 26-27 + this run) all confirm same block.

## Twitter/X — ALL FRONTENDS DEAD
| Nitter instance | Status |
|-----------------|--------|
| nitter.net | \"nitter.net is offline\" |
| nitter.unix.lgbt | Connection refused (HTTP 000) |
| nitter.snopyta.org | Connection refused |
| nitter.13ad.dev | Connection refused |
| nitter.kavin.rocks | 502 Bad Gateway |
| nitter.tiekoetter.com | 429 Too Many Requests |

Search queries return empty. No working alternative frontend as of Aug 27, 2026.
- Twitter's official API now requires paid tier (Basic $100/mo minimum); out of scope.
- xurl CLI works for individual account reads but not bulk prospecting.

## YouTube — NEAR-ZERO YIELD
Tested 10 mid-tier crypto channels (cycle102, Aug 27 2026):
```
CryptoCasey, BitsBeats, BenjaminCowen, AltCoinTalks, TheCryptoLark,
CryptoStache, DappUniversity, CryptoBusy, TheCryptoDog, SatoshiStreetBets
```
Yield: **1/10 channels** (DappUniversity → gregory@dappuniversity.com).
- 1M+ subscriber channels route to management agencies, not creators.
- Mid-tier channels hide contact info behind JS hydration; initial curl HTML rarely has email.
- `youtube-channel-prospecting` skill is similarly degraded.

## Aug 28, 2026 Verification
- Reddit: `old.reddit.com/r/CryptoCurrency.json` returns login-wall HTML with message: "Your request has been blocked due to a network policy. Try logging in or creating an account..."
- Twitter/X: nitter.net shows "nitter.net is offline", other instances connection refused or 502.
- YouTube: checked @CryptoCasey, no email in initial HTML.

## Operational Rule
When user/cron prompt says "Check Reddit/Twitter/YouTube":
1. Verify the block ONCE per cycle (saves wasted time vs just trusting this doc).
2. Document the finding in this file.
3. Pivot IMMEDIATELY to GitHub commit harvesting (the skill's PRIMARY source, 38-78% yield).

**Don't waste cycles on social media** — even one verification curl per source = 30s, vs ~5 min of productive GitHub mining yielding 10+ leads.

## Replacement Source: GitHub Commit Harvesting
Per cycle102 results, opening fresh unmined repos at depth 50-100 yields 2-9 fresh leads per repo:
- `ethereum/web3.py`, `ChainSafe/lodestar`, `cardano-foundation/cardano-wallet`, `polkadot-js/apps`, `trustwallet/wallet-core`, `zondax/ledger-cosmos`, `rust-bitcoin/rust-bitcoin`, `bnb-chain/bsc` — all productive in cycle102.
- See SKILL.md "Source Type 1: GitHub Commit Email Harvesting" section.