# Crypto Scout — Effective GitHub Search Queries for Fresh Repos (Sep 6, 2026)

## Effective Search Queries Used in Session

These queries successfully found fresh, unmined repositories with low scam contamination when the legacy clone pool was saturated (~100% collision rate).

### Query Patterns That Worked Well

1. **Bitcoin + Rust (mining/tooling focus)**
   ```
   bitcoin language:rust stars:>20 pushed:>2026-08-01
   ```
   - Found: `reardencode/rbitcoin` (35 stars), plus others
   - Yield: High-quality Rust Bitcoin tooling contributors

2. **Ethereum + Solidity (DeFi/smart contract focus)**
   ```
   ethereum smart-contract language:solidity stars:>20 pushed:>2026-08-01
   ```
   - Note: Some queries returned empty/JSON errors (rate limiting or no results)
   - When successful: Found DeFi protocol repos

3. **DeFi + Ethereum + TypeScript (frontend/tooling focus)**
   ```
   defi ethereum language:typescript stars:>30 pushed:>2026-08-01
   ```
   - Found: `DimensionDev/Maskbook` (1583 stars) - though this turned out to be a wallet app
   - Better results with lower star thresholds for newer repos

4. **Lightning Network + Bitcoin + Go**
   ```
   lightning-network bitcoin language:go stars:>15 pushed:>2026-08-01
   ```
   - Found: `ngx-l402/ngx-l402` (53 stars) - Lightning-related
   - Also found: `lightninglabs/aperture` (268 stars), `lightninglabs/neutrino` (977 stars)

5. **Bitcoin + C++ (core protocol variations)**
   ```
   bitcoin language:c++ stars:>10 pushed:>2026-07-01
   ```
   - Found: `fedimint/fedimint` (695 stars), `fedimint/fedimint-sdk` (38 stars)
   - Fedimint protocol implementations

### Key Parameters for Fresh Repo Discovery

- **`pushed:>DATE`**: Critical for finding recently active repos (use dates 2-4 weeks back)
- **`stars:>MIN`**: Lower thresholds (10-30) find newer repos; higher thresholds (100+) find established but possibly mined repos
- **Language filters**: Help target specific ecosystems (rust for Bitcoin tooling, solidity for Ethereum, go for Lightning)
- **Topic filters**: `topic:bitcoin`, `topic:defi` can help but sometimes too broad

### Scam Filtering Reminder

Always apply SCAM_WORDS filter to results:
```
drain, fake, flash, scalper, sniper, lp-bot, fake-balance, checker, sender, 
tonkeeper, robinhood, polymarket, usdt, trx, flashloan, ai-trade-bot, drainer
```

Check both repo name and description for these terms.

### Results from This Session

Using these query patterns, discovered and cloned 15 fresh repos including:
- `fedimint/fedimint` (Fedimint protocol)
- `fedimint/fedimint-sdk` (Fedimint SDK)
- `reardencode/rbitcoin` (Rust Bitcoin library)
- `ngx-l402/ngx-l402` (Lightning implementation)
- `DimensionDev/Maskbook` (Bitcoin wallet - use with caution, verify not scam)
- `ccxt/ccxt` (Crypto exchange trading library - established but still yielded)
- `p2poolv2/p2poolv2` (Bitcoin mining pool)
- `stacks-sbtc/sbtc` (Stacks Bitcoin bridge)
- `lifinance/contracts` and `lifinance/widget` (DeFi yield aggregator)
- `xlnfinance/xln` (DeFi protocol)
- `RabbyHub/Rabby` (Wallet interface)
- `OneKeyHQ/app-monorepo` (Hardware wallet)
- `trezor/trezor-firmware` (Hardware wallet - established but yielded)
- `ElementssProject/lightning` (Lightning implementation)
- `BlockstreamResearch/secp256k1-zkp` (Cryptography library)

These repos yielded 36 raw candidates before filtering, which after deduplication and validation provided 10 fresh prospects for insertion.

## Recommendation for Future Cycles

When legacy pool collision rate exceeds 25%:
1. Use GitHub Search API with `pushed:>DATE` (DATE = 2-4 weeks ago) and `stars:>10-30` 
2. Apply language/topic filters based on target ecosystem
3. Filter results through SCAM_WORDS blocklist
4. Clone fresh repos with appropriate depth (50 for >500 stars, 100 for <500 stars)
5. Apply standard crypto-scout filtering and deduplication