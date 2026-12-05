# Session: 2026-09-04 crypto-scout API complement run
Skill: crypto-scout + crypto-scout-api-complement
DB: people_unified

## RESULTS
- 10 new prospects inserted via GitHub Search API + Commits API (API complement approach)
- All 10/10 verified via JOIN query
- DB total crypto-scout: 2387 records (previously 2377)
- Method: API complement (clone pool saturated at ~45%+ collision rate)

## WHY API COMPLEMENT
- The 60-repo clone pool is saturated — collision rate ~45-74%
- Per crypto-scout skill: "when collision rate exceeds 25%, treat it as a signal to mine new repos before running another cycle"
- Reddit/Twitter/YouTube confirmed DEAD (blocked as of Aug 28, 2026) — GitHub is the only working source

## PROSPECTS INSERTED (IDs in people.people / people.emails)

| # | First Name | Last Name | Email | Repo | Tags |
|---|-----------|-----------|-------|------|------|
| 1 | Matteo | Almanza | matteo@stackslabs.com | stacks-sbtc/sbtc | crypto, developer |
| 2 | Enrico | Rubboli | rubboli@gmail.com | mintlayer/mintlayer-core | crypto, developer |
| 3 | Sergey | Chystiakov | anyxem@gmail.com | mintlayer/mintlayer-core | crypto, developer, privacy-conscious |
| 4 | Oliver | Anyanwu | oliver.anyanwu@aol.com | mintlayer/mintlayer-core | crypto, developer |
| 5 | Bartek | Tofel | bartek.tofel@smartcontract.com | smartcontractkit/chainlink-testing-framework | crypto, defi, developer |
| 6 | Alasdair | Thichonov | alasdair.thichonov@outlook.com | alxtikhonov/web3load | crypto, developer |
| 7 | Swaroop | Maddu | swaroop@osec.io | otter-sec/anchor | crypto, defi, developer |
| 8 | Syed | Rizvi | rizvi4600779@cloud.neduet.edu.pk | otter-sec/anchor | crypto, developer |
| 9 | Jacob | Schuler | j@cob.sh | lightninglabs/lndinit | crypto, bitcoin, developer |
| 10 | Peter | Rounce | peter@rounce.me.uk | boltcard/boltcard | crypto, bitcoin, developer |

## REPOS SEARCHED (GitHub API)
| Query | New Repos Found | Skipped (in clone pool) |
|-------|-----------------|------------------------|
| bitcoin defi language:rust | gemwalletcom/wallet, UdotCASH/ucash-rust, stacks-sbtc/sbtc, mintlayer/mintlayer-core, abdulwahed-sweden/Bitcoin-Sentinel | — |
| ethereum smart-contract language:go | gNimit/Geth-Indexer, smartcontractkit/chainlink-testing-framework, Oresoft3481/chain, NibiruChain/nibiru, alxtikhonov/web3load | — |
| solana program language:rust | solana-playground/solana-playground, otter-sec/anchor, swastikkakran/Solana-School-Fall-Class-2026, baigi-bawander/trust_stake, dwallet-labs/ika | — |
| lightning network language:go | yashasreal/pokedexcli, lightninglabs/chantools, lightninglabs/lndinit, boltcard/boltcard | lightningnetwork/lnd |
| cosmos sdk language:go | ny4rl4th0t3p/nodemap, nolus-protocol/nolus-core, kenyahewitt/ire-blockchain, dp-web4/ACT | cosmos/cosmos-sdk |

## EXECUTION NOTES
- Pre-flight: terminated idle PG connections (11 terminated)
- Loaded 2,567,741 existing emails for dedup
- Searched 5 API queries × 5 repos = 25 repos (minus skips = 23 new repos)
- Fetched 30 commits per repo via Commits API (zero rate-limit issues — 10/60 used)
- 21 clean candidates after all filters (email validation, name parsing, DB dedup, intra-set dedup, org/validator keyword filter, scam repo filter)
- Selected 10 with ProtonMail/quality priority + domain diversity
- Insert pattern: CTE atomic (WITH ins AS ... RETURNING id → INSERT INTO emails)
- Verification: JOIN query on people.people + people.emails — 10/10 confirmed

## FILTERS APPLIED
- Bot domains: noreply.github.com, users.noreply.github.com, github.com
- Corporate domains: google.com, microsoft.com, ibm.com, apple.com, etc. (NOT crypto org employee domains like @algorand.com, @ledger.com)
- Role prefixes: admin, info, support, contact, hello, team, root, postmaster
- Scam words in repo name: drain, fake, flash, scalper, sniper, lp-bot, etc.
- Org keywords in surname: labs, validation, validator, staking, node, pool, group, ops, deploy, service, foundation, protocol, research, capital, ventures, network, dao, team, inc, ltd, llc, corp, limited
- Junk name tokens: agent, user, anonymous, unknown, root, lnky, me0w, etc.
- NFKD accent normalization (Łukasz→Lukasz, Ömer→Omer)
- Last-First reversal detection via email local-part heuristic
- Name suffix stripping (Jr, Sr, II, III, IV, V, PhD, Esq)
- Parenthetical name parsing ("handle (Real Name)" → "Real Name")
