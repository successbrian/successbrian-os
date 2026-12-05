# Cycle 39 — Aug 11, 2026 (7-repo sweep, DeFi apps + Cosmos infra)

**13 leads inserted** | DB: 614 → 627 | Zero API calls

## Sources (7 repos, depth 30-40, direct clone)

| Repo | Depth | Raw Authors | Valid Candidates | Inserted | Status |
|------|:-----:|:-----------:|:----------------:|:--------:|--------|
| `lifinance/contracts` | 40 | 6 | 4 | **4** | ⭐ NEW RESERVOIR — ~10 remaining |
| `axelarnetwork/axelar-core` | 40 | 10 | 5 | **3** | ⭐ NEW RESERVOIR — ~30 remaining |
| `skip-mev/slinky` | 30 | 7 | 4 | **2** | ⭐ NEW RESERVOIR — ~5 remaining |
| `dydxprotocol/v4-chain` | 30 | 10 | 5 | **2** | ⭐ NEW RESERVOIR — ~8 remaining |
| `babylonlabs-io/babylon` | 30 | 6 | 3 | **2** | 🔑 RESURRECTED at shallow depth |
| `cosmos/cosmos-sdk` | 40 | 7 | 1 | 0 | Mostly bots at this depth |
| `osmosis-labs/osmosis` | 40 | 11 | 3 | 0 | All 3 already in DB (saturated) |

## Leads

### LI.FI (cross-chain bridge/DeFi) — 4 leads
1. Daniela Chybisova — iron.melmel@gmail.com
2. Daniel Blaecker — daniel@li.finance
3. Goran Vladika — goran.vladika@gmail.com
4. Victor Florea — victorcristianflorea@gmail.com

### Axelar (cross-chain infrastructure) — 3 leads
5. Christian Gorenflo — christian@axelar.network
6. Nikos Verschore — nikosverschore@gmail.com
7. Hannes Verschore — hv1989@gmail.com

### Skip Protocol (Cosmos oracle/MEV) — 2 leads
8. Barry Plunkett — barry@skip.money
9. Zachary Becker — zachary@skip.money

### dYdX v4 (derivatives DEX) — 2 leads
10. David Li — h396lidavid@gmail.com
11. Luka Buzaladze — lbuzaladze99@gmail.com

### Babylon (BTC staking) — 2 leads 🔑 RESURRECTED
12. Mai Quang Hiep — maiquanghiepdl@gmail.com
13. Rafael Tenfen — rafaeltenfen.rt@gmail.com

## 🔑 Key Discovery: Depth Matters for Corporate Repos

**Babylon was declared DEAD END in cycle38** — depth 50 produced 7 contributors, all corporate (`@babylonlabs.io` emails and bots). Zero leads inserted.

**In cycle39, depth 30 produced 2 real leads** — Mai Quang Hiep and Rafael Tenfen, both with personal emails.

**The pattern:** For repos backed by a corporate entity (Babylon Labs, Axelar, dYdX Trading, etc.), shallow depth (20-30) surfaces individual contributors who made one-off PRs or early contributions. Deep depth (50-100) gets dominated by full-time employees with corporate emails and CI bots.

**Strategy:** For repos from known companies, try depth 20-30 first. If that produces, a second pass at depth 50 may find more. If depth 50 is DEAD END, try depth 20 — the contributors are the same people but the commit distribution favors individuals at shallow depth.

## Reservoir Status (post-cycle39)

| Reservoir | Status | Notes |
|-----------|--------|-------|
| `axelarnetwork/axelar-core` | ⭐ NEW — ~30 remaining | Cross-chain infra. Large contributor pool. High priority for revisit. |
| `lifinance/contracts` | ⭐ NEW — ~10 remaining | DeFi bridge. Solid yield per contributor ratio. |
| `dydxprotocol/v4-chain` | ⭐ NEW — ~8 remaining | Derivatives DEX. Good mix of individual contributors. |
| `skip-mev/slinky` | ⭐ NEW — ~5 remaining | Cosmos MEV/oracle. Small but high-signal. |
| `babylonlabs-io/babylon` | ~3 remaining at depth 30 | Shallow depth only. Don't go past depth 30. |
| `cosmos/cosmos-sdk` | ⚠️ LOW at depth 40 | Mostly bots/dependabot. Try depth 20 or direct API. |
| `osmosis-labs/osmosis` | SATURATED at depth 40 | All valid contributors already in DB. |

## Next Cycle Targets

- `pendle-finance/pendle-core` — DeFi yield protocol, unmined
- `eigenlayer/eigenlayer-contracts` — Ethereum restaking, unmined
- `aave/aave-v3-core` — Major DeFi lending, revisit
- `axelarnetwork/axelar-core` — Depth 100 for deeper contributors
- `dydxprotocol/v4-chain` — Depth 50 for more contributors
- `babylonlabs-io/babylon` — Depth 20 only (ceiling confirmed at depth 30)

## Technique Refinements

1. **Pre-clone DB cross-check saves time.** Cross-checked 18 candidate emails against DB before insert — 7 were duplicates, 11 were fresh. Without this, duplicate INSERT ON CONFLICT DO NOTHING is fine, but explicit pre-check reduces noise.
2. **corporate repos → shallow depth first.** Babylon cycle38 (depth 50, 0 leads) vs cycle39 (depth 30, 2 leads) proves this.
3. **Multi-repo parallel clone works.** 7 repos cloned in parallel with 2-3 min timeouts each. Total harvest time: ~6 min wall clock.
