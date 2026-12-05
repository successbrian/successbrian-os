# Crypto Scout Sep 17 Cycle — Saturation Escalation Findings

## Context
Sep 17, 2026 crypto-scout cycle. GitHub Search API unavailable (GITHUB_TOKEN empty, 401). Reddit/Twitter permanently blocked. YouTube saturated. GitHub commit cloning was the only viable method.

## Platform Status (Confirmed)
- Reddit: 403 permanent block
- Twitter/X: 401 permanent block (1/13 tested: CryptoWendyO ProtonMail only)
- YouTube: saturated (0 net-new from 40+ known channels)
- HN Algolia: 0 hits for crypto/bitcoin/ethereum/defi/blockchain Show HN (DEAD - not saturated, actually empty)

## Repo Saturation Results

### Primary Crypto Repos (Saturated - 95%+ DB-hit)
| Repo | Raw Contacts | Already in DB | Status |
|------|-------------|---------------|--------|
| smartcontractkit/chainlink | ~150+ | ~95% | SATURATED |
| ethereum/web3.py | ~30+ | ~95% | SATURATED |
| aave/aave-v3-core | ~20+ | ~95% | SATURATED |
| zeta-chain/node | ~15+ | ~95% | SATURATED |

### Adjacent Ecosystem Repos (NOW ALSO SATURATED - NEW Sep 17 finding)
| Repo | Raw Contacts | Already in DB | Status |
|------|-------------|---------------|--------|
| ensdomains/ens | 31 | 30/31 (97%) | SATURATED |
| openzeppelin/openzeppelin-contracts | 31 | ~95% | SATURATED |
| uniswap/v4-core | 31 | ~95% | SATURATED |
| curvefi/curve-contract | 31 | ~95% | SATURATED |
| compound-finance/compound-protocol | 31 | ~95% | SATURATED |

### Fresh Yield (Net-New)
7 net-new leads across all 10 repos:
1. Charlie Allombert <charlie.allombert@gmail.com> - Curve/research
2. Diana Kocsis <diana.kocsis@uniswap.org> - Uniswap
3. Josefj Jelacic <jelacic.josef@gmail.com> - ENS
4. Mike Carson <ca98am79@gmail.com> + mike@humbly.com - ENS (2 emails)
5. Radina Talanova <nt.radina@gmail.com> - L2BEAT/l2beat
6. Hugo Masclet <git@hugom.xyz> - Uniswap V4 periphery
7. Abdulla Abdulla <abdulla.alkamil@coinbase.com> - Uniswap V4 periphery

## Key Findings
1. Adjacent ecosystem repos now 95%+ saturated - saturation pivot buys only 2-3 cycles before those also exhaust
2. HN Algolia crypto search returns 0 hits - empty, not saturated. HN founder-GitHub pipeline unusable for crypto
3. Solana clone stale - solana-labs/solana depth-50 returned March 2024 commits only. Check freshness before cloning
4. Mike Carson (MintMe founder) - 2 emails, completely new to DB

## DB State After Cycle
- people.people (crypto-scout): 3,055 to 3,062 (+7)
- people.emails (crypto-scout): 3,023 to 3,031 (+8)
- Insert IDs: 290645506-290645512

## Next Cycle Priorities
1. Obtain GitHub Search API token for fresh repo discovery
2. Target completely new repo categories: crypto payment, DAO tooling, wallet infrastructure, blockchain explorers
3. Full-contributor sweeps (--filter=blob:none --no-checkout) on mega-repos in new ecosystems
4. Track per-repo saturation: >95% DB-hit means EXHAUSTED, rotate
