# Crypto Scout — Cycle43 (Aug 13, 2026)

**Result: 18 net-new leads. DB: 713 → 731 (people), 741 → 759 (emails).**

## Key discovery: bitcoin depth 300 is a LARGE fresh reservoir

`git clone --depth 300` on `bitcoin/bitcoin` produced **1,490 unique authors** and **469 candidates** after filtering + dedup against the full 7.2M-row email table. This is NOT just the "fresh layer" that cycle42 surfaced (7 names) — depth 300 opens a genuinely large window of contributors who were never visible at depth 50/100.

**Recommendation:** default to `--depth 300` for `bitcoin/bitcoin` going forward. Estimated ~150+ uncontacted candidates remain at this depth even after cycle43's 16 picks.

## Repos mined this cycle (11 clones)

| Repo | Result |
|------|--------|
| `bitcoin/bitcoin` (depth 300) | ✅ 16 leads (huge fresh window) |
| `Uniswap/v3-core` (depth 100) | ✅ 1 lead (Connor Martin @uniswap.org) |
| `Uniswap/v3-periphery` (depth 100) | ✅ 2 leads (Alex Karys; Connor Martin overlap) |
| `marinade-finance/liquid-staking-program` (depth 50) | 0 new (saturated) |
| `saber-hq/stable-swap` (depth 50) | 0 new (saturated) |
| `jito-foundation/jito-solana` (depth 50) | 0 new (saturated) |
| `coral-xyz/anchor` (depth 100) | 0 new (saturated) |
| `CosmWasm/wasmd` (depth 50) | 0 new (saturated/filtered) |
| `neutron-org/neutron-sdk` (depth 50) | 0 new (saturated/filtered) |
| `helium/helium-program-library` (depth 50) | 0 new (saturated) |
| `polymerdao/polymer` (depth 50) | ❌ clone FAILED (auth-gated/renamed) |

## 18 inserted leads

| ID | Name | Email | Source |
|----|------|-------|--------|
| 236467714 | Connor Martin | connor@uniswap.org | Uniswap/v3-core (Uniswap Labs engineer) |
| 236467715 | Alex Karys | akarys92@gmail.com | Uniswap/v3-periphery |
| 236467716 | Daniel Larimer | dlarimer@gmail.com | bitcoin (EOS/Steem founder) |
| 236467717 | Alexander Kjeldaas | alexander.kjeldaas@gmail.com | bitcoin |
| 236467718 | Alex Waters | ampedal@gmail.com | bitcoin |
| 236467719 | Alistair Buxton | a.j.buxton@gmail.com | bitcoin |
| 236467720 | Andrey Alekseenko | al42and@gmail.com | bitcoin |
| 236467721 | Arnav Singh | arnavion@gmail.com | bitcoin |
| 236467722 | Matthew Baas | matthew.baas@gmail.com | bitcoin |
| 236467723 | Benoit Verret | verret.benoit@gmail.com | bitcoin |
| 236467724 | Blake Jakopovic | blake.jakopovic@gmail.com | bitcoin |
| 236467725 | Calvin Owens | jcalvinowens@gmail.com | bitcoin |
| 236467726 | Chakib Benziane | chakib.benz@gmail.com | bitcoin |
| 236467727 | Conrado Gouvea | conradoplg@gmail.com | bitcoin |
| 236467728 | Dan Loewenherz | dloewenherz@gmail.com | bitcoin |
| 236467729 | Douglas Chimento | dchimento@gmail.com | bitcoin |
| 236467730 | Duncan Dean | duncangleeddean@gmail.com | bitcoin |
| 236467731 | Emil Engler | emilstud2015@gmail.com | bitcoin |

## Pitfall discovered: name-only dedup false positives

A broad name-dedup query (`WHERE lower(last_name)=X AND lower(first_name)=Y`) against the full `people.people` table (205M rows) returns coincidental common-name collisions from unrelated sources — `fec_donor_2022`, `thatsthem_relative`, etc. These are DIFFERENT people, not crypto-lead dupes.

- "Connor Martin" (Uniswap Labs engineer) collided with 3 unrelated `fec_donor` rows.
- "Daniel Larimer" collided with a `thatsthem_relative` row.

**Rule:** dedup crypto leads by (a) email (against `people.emails`, the indexed table) and (b) `source='crypto-scout'` name match. Do NOT treat name collisions from other sources (fec_donor, thatsthem, etc.) as dupes — they're public-records people-data, not crypto leads.

## No ProtonMail candidates this cycle

The 4 ProtonMail-family candidates found were all rejected:
- "Jg General" (jg.general@protonmail.com) — "General" not a surname
- "Saibato Naga" (saibato.naga@pm.me) — "Naga" suspicious
- "Somber Night" (somber.night@protonmail.com) — pseudonym
- "W. J. van der Laan" (laanwj@protonmail.com) — Wladimir, already in DB (dupe)

## Notes on filter robustness

The filter script (`/tmp/crypto43_filter.py`) loaded the full 7.2M-row `people.emails` table into a set for cross-source email dedup. 92GB RAM machine handled it fine. This caught cross-source email dupes that a crypto-scout-only dump would miss.
