# Crypto Scout Sep 19 2026 — Exchange/Wallet/Lightning Fresh Tier

## Context
Core DeFi repos (chainlink, aave, uniswap, bitcoin, go-ethereum) at 95%+ DB saturation. Adjacent-ecosystem repos (ENS, IPFS, Compound, Curve, LayerZero) also saturated (Sep 18 confirmed). Need fresh contributor pools.

## Strategy: Exchange/Wallet/Lightning Repos
Pivoted to exchange/wallet/lightning repos — completely different contributor pool from core DeFi devs.

### Repos Cloned & Results (Sep 19, 2026)
| Repo | Domain | Yield |
|------|--------|-------|
| nardew/cryptoxlib-aio (152★) | Crypto exchange API | Fresh |
| Drakkar-Software/OctoBot-Trading (136★) | Trading bot | Fresh |
| rapmd73/JackrabbitRelay (120★) | Trading bot | Fresh |
| lightninglabs/lndmon (160★) | Lightning monitor | Fresh |
| getAlby/nostr-wallet-connect (114★) | Wallet | Fresh |
| BitBoxSwiss/bitbox-base (83★) | Hardware wallet | Fresh |
| goincrypto/cryptocom-exchange (71★) | Exchange API | Fresh |
| gemwalletcom/wallet (317★) | Wallet | Fresh |

### Results
- 48 unique candidates from core repos → 45 already in DB (93.75% saturation)
- 11 net-new from exchange/wallet/lightning repos
- 10 inserted into DB (IDs 290769272-290769281), all verified

### Quality Patterns Observed
- **BitGo** (@bitgo.com): Crypto custody company employees — high quality, company domain (+4)
- **Strike** (@strike.me): Crypto payments app — good signal, company domain
- **Consol** (@consol.de): Hardware wallet company — company domain
- **AjCrowe** (@ajcrowe.io): Personal domain, crypto developer
- **Gmail/Outlook/Proton**: Personal domains common, acceptable for outreach

### Key Insight
Exchange/wallet/lightning repos are the WORKING fresh tier when core DeFi AND adjacent ecosystems are saturated. Their contributors (exchange API devs, wallet SDK devs, Lightning infrastructure devs) have minimal overlap with DeFi protocol devs.

### Recommended Next Repos
- Web3.js / ethers.js (wallet SDK, large contributor pool)
- WalletConnect / RainbowKit / wagmi (wallet infrastructure)
- Coinbase SDK (exchange API, large contributor pool)
- Blockstream/liquid (Bitcoin DeFi, distinct from Ethereum DeFi)
- Ocean Protocol (data exchange, crypto-adjacent)
