# Sep 5, 2026 — Crypto Scout Parallel Fresh Repo Cycle

## Context
Production 60-repo clone pool saturated (~60% name collision). Fresh repo discovery via GitHub Search API + parallel direct clone → 9 new prospects in 15.4s.

## Repos Mined (17 repos, NOT in production pool)
| Repo | Stars | Category |
|------|-------|----------|
| rust-bitcoin/rust-bitcoin | 1,683 | Bitcoin Rust |
| lightningdevkit/rust-lightning | 1,213 | Lightning Rust |
| Blockstream/electrs | 12 | Lightning |
| spesmilo/electrum | 8,579 | Lightning wallet |
| lnbits/lnbits | 1,235 | Lightning accounts |
| fedimint/fedimint | 695 | Bitcoin Rust federation |
| RoboSats/robosats | 1,030 | P2P Lightning exchange |
| lifinance/contracts | 212 | Cross-chain DeFi |
| otter-sec/anchor | 5,127 | Solana/Aptos framework |
| anza-xyz/solana-sdk | 256 | Solana tooling |
| solana-playground/solana-playground | 963 | Solana |
| dwallet-labs/ika | 205 | Cross-chain |
| lnd-rs/lnd | 0 | Bitcoin/Lightning (auth-gated? 0 candidates) |
| gemwalletcom/wallet | 55 | Bitcoin Rust wallet |
| lightning-uq-box/lightning-uq-box | 229 | Lightning |
| toneloc/stable-channels | 125 | Lightning channels |
| lukechilds/anzen | 63 | Bitcoin Rust |

## Pipeline
1. **GitHub Search API** (5 queries, 5 repos each = 25 repos): `bitcoin+language:rust`, `ethereum+language:go`, `lightning+network+language:python`, `defi+smart+contract+language:typescript`, `solana+program+language:rust`
2. **SCAM_WORDS filter** applied to repo names (drain, fake, flash, scalper, sniper, lp-bot, fake-balance, checker, sender, tonkeeper, robinhood, polymarket, usdt, trx, flashloan, ai-trade-bot, drainer)
3. **Parallel clone** (ThreadPoolExecutor, 6 workers) — depth 150
4. **Commit author extraction**: 160 raw authors → 154 unique emails
5. **Targeted email dedup (IN-list)**: 93 dupes removed → 63
6. **Name collision check (point-lookup)**: 38 collisions caught → 25 clean
7. **Selection**: 9 inserted (prioritized: hardware wallet employee @ledger.fr, DeFi employee @li.finance, strong name-email correlation, privacy-conscious domains)

## Results
- **9 prospects inserted** (IDs 288631271–288631280)
- 1 ProtonMail (Josh Geden @duck.com — privacy-conscious tag)
- 1 Hardware wallet employee (Ilya Artemov @ledger.fr)
- 1 DeFi employee (Semir Ramovic @li.finance)
- All 9 verified via independent JOIN query
- DB crypto-scout: 2,400 → 2,409 (2 existing records updated: Wendy Oliver + Robert Nagy)

## YouTube Supplemental
- Scraped 70 mid-tier crypto channels
- **Only 1 personal email found**: CryptoWendyO@protonmail.com (Wendy Oliver)
- All others: business/contact emails only (contact@, info@, hello@, sponsor@)
- Confirmed: YouTube yields business emails, rarely personal outreach emails

## Reddit/Twitter
- Reddit: HTTP 403 (blocked by network policy)
- Twitter: HTTP 404 (blocked by network policy)
- Consistent with skill documentation since Aug 2026

## Key Technical Learnings

### 1. Parallel Clone Execution Pattern (NEW)
```python
with ThreadPoolExecutor(max_workers=6) as pool:
    futures = {pool.submit(clone_extract, r): r for r in REPOS}
    for f in as_completed(futures):
        ...
```
- 17 repos cloned in **15.4s** vs ~1000s sequential
- Each repo: ~1-3s clone + extract at depth 150
- **Critical**: Pre-flight `rm -rf /tmp/cs_fresh_parallel` + terminate idle PG connections

### 2. Targeted Email Dedup (IN-list) — Avoids Full DB Scan
```python
# Collect candidate emails FIRST
candidate_emails = set(email.lower() for fn,ln,email,name in all_candidates)
# Build IN-list query
email_list = ",".join(f"'{e.replace(\"'\", \"''\")}'" for e in sorted(candidate_emails))
query = f"SELECT lower(email) FROM people.emails WHERE lower(email) IN ({email_list});"
```
- **Before**: Full `GROUP BY lower(email)` on 2.5M+ emails → 60s+ query, timeout risk
- **After**: Point-lookup on ~150 candidate emails → <1s
- Same semantic result (cross-source dedup), 60x faster

### 3. Fresh Repo Saturation Signal
- Even fresh repos show ~60% name collision rate
- Bitcoin Core / Rust Bitcoin / Lightning ecosystems already heavily mined
- **Action**: Expand Search API to Cosmos app chains, Aptos Move, niche DeFi periphery

### 4. YouTube Channel Reality Check
- 70 channels scraped, only CryptoWendyO yielded personal email
- Business emails dominate (contact@, info@, sponsors@, team@)
- **Recommendation**: Deprioritize YouTube; use only for known high-value channels

## Script Used
`/tmp/cs_fresh_parallel.py` — one-off parallel implementation with all pitfall fixes.
Production script `crypto_scout_targeted_cycle.py` clones sequentially (~1000s).
Recommendation: Integrate parallel clone + targeted dedup into production script.

## Verification
```sql
SELECT p.id, p.first_name, p.last_name, e.email
FROM people.people p
JOIN people.emails e ON p.id = e.person_id
WHERE p.source = 'crypto-scout'
AND p.id >= 288631271
ORDER BY p.id;
```
All 9 new + 2 existing verified.