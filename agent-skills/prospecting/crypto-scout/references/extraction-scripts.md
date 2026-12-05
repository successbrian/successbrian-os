# Extraction Scripts Reference

## crypto_extract_fresh_repos.py
**Location:** `scripts/crypto_extract_fresh_repos.py`
**Purpose:** Clone fresh unmined repos, extract commit authors, filter for valid leads, output JSON for process_leads.py
**Proven:** Aug 29, 2026 — 53 raw → 14 inserted (DB 1646→1660)

### Repos in this script (all HTTP 200, non-auth-gated):
1. `hummingbot/hummingbot` — trading bot (7 leads)
2. `stellar/stellar-core` — L1 blockchain (1 inserted)
3. `near/nearcore` — L1 blockchain (11 raw, 0 after dedup)
4. `galacticcouncil/hydration-node` — Polkadot DeFi (2 inserted)
5. `irnb/crypto-papers` — research (0 after dedup)
6. `askmike/gekko` — trading bot (7 inserted) ⭐ HIGHEST YIELD
7. `balancer/balancer-v2-monorepo` — DeFi DEX (0 after dedup)
8. `pancakeswap/pancake-swap-core` — DeFi DEX (0 after dedup)
9. `liquity/dev` — DeFi lending (0 after dedup)

### Usage:
```bash
python3 scripts/crypto_extract_fresh_repos.py
# Outputs /tmp/crypto_raw_leads.json
python3 scripts/crypto_scout_process_leads.py --leads-file /tmp/crypto_raw_leads.json
```

## crypto_scout_cycle.py (built-in)
**Location:** `scripts/crypto_scout_cycle.py`
**Purpose:** Original cycle script with baseline repos (7 repos from Aug 28)
**Note:** Does not include Aug 29 fresh repos — use crypto_extract_fresh_repos.py for expanded set

## crypto_scout_process_leads.py
**Location:** `scripts/crypto_scout_process_leads.py`
**Purpose:** Dedup against DB (email + name collision), build CTE SQL, atomic insert
**Proven:** All cycles since Aug 2026