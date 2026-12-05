# Cycle 40 — Aug 11, 2026 (Bitcoin depth 100 revival, 10-lead cycle)

- **10 new people + 10 email additions** from 8 repos cloned
- **DB: 627 → 637** crypto-scout records

## Wave 1: Core repos

| Repo | Depth | Raw | Valid | New Leads | Status |
|------|-------|-----|-------|-----------|--------|
| `bitcoin/bitcoin` | 100 | 45,320 | 673 | **8 new** | ⭐ STILL PRODUCTIVE — 426 uncontacted candidates |
| `cosmos/cosmos-sdk` | 50 | 50 | 1 | 0 | ⚠️ SATURATED — 7 unique authors, all in DB |
| `aave/aave-v3-core` | 50 | 103 | 10 | 0 | ⚠️ SATURATED — 23 authors, all in DB |
| `Uniswap/uniswap-v4-core` | 50 | 57 | 3 | 0 | ⚠️ SATURATED — all in DB |

## Wave 2: Saturated repos (all contributors already known)

| Repo | Depth | Result |
|------|-------|--------|
| `solana-labs/solana` | 50 | 4 candidates, all in DB |
| `smartcontractkit/chainlink` | 50 | 4 candidates, all in DB |
| `foundry-rs/foundry` | 50 | 0 valid candidates |
| `freqtrade/freqtrade` | 50 | 3 candidates, all in DB |

## New auth-gated repos discovered

| Repo | Error |
|------|-------|
| `Uniswap/uniswap-v4-periphery` | `could not read Username` |
| `helix-bridge/helix-contracts` | `could not read Username` |

## New People (10)

| Name | Email | Repo | Signal |
|------|-------|------|--------|
| Brian Liotti | bliotti@protonmail.com | bitcoin | ⚡ProtonMail |
| Nima Yazdanmehr | yazdanmehr@protonmail.com | bitcoin | ⚡ProtonMail |
| Addy Yeow | ayeowch@gmail.com | bitcoin | |
| Alexey Poghilenkov | leshiy12345678@gmail.com | bitcoin | |
| Alexey Vesnin | serxis@gmail.com | bitcoin | |
| Alex Groce | agroce@gmail.com | bitcoin | |
| Alon Muroch | alonmuroch@gmail.com | bitcoin | |
| Anditto Heristyo | anditto.heristyo@gmail.com | bitcoin | |
| Felix Fan | fankejin@gmail.com | chainlink | |
| Matthias Xmatthias | xmatthias@outlook.com | freqtrade | |

## Email additions to existing (10)

Danny Lee (robot-visions@protonmail.com), William Bright (wbright@protonmail.com), Alessandro Decina, Andrew Fitzgerald, Haoran Yi, Bruno Moura, John Chang, Jordan Krage, Christian Hansen, Stefano Ariestasia.

## YouTube status

**DEAD with current stack.** YouTube About pages are JS-rendered. `curl` returns empty HTML (no email regex matches). SearXNG `web_extract` backend refuses YouTube URLs ("search-only backend"). Without browser automation (Playwright/puppeteer), YouTube is inaccessible. Browser tools work but cost-prohibitive for bulk scouting.

## Key insights

1. **bitcoin/bitcoin depth 100 is NOT dry.** The skill said "⚠️ EFFECTIVELY DRY at depth 50 — Retire depth-50 clones" but depth 100 surfaces a different contributor pool. 4 ProtonMail users captured this cycle. ~426 uncontacted candidates remain. Recommend depth 100 clones for bitcoin going forward.
2. **cosmos-sdk fully saturated** at depth 50. Only 7 unique authors (mostly @cosmoslabs.io corporate + Eric Warehime already in DB). The "500+ contributors" reservoir claim is misleading at shallow depth — most are bots or corporate. Retire.
3. **Auth-gated repos expanding.** Uniswap v4-periphery joined the growing list. helix-contracts also gated. This trend (protocols moving repos private) is accelerating.
4. **YouTube requires browser stack.** The `web_extract` approach doesn't work with SearXNG. Consider a dedicated YouTube scout with Playwright/browser tools if YouTube leads are needed.
