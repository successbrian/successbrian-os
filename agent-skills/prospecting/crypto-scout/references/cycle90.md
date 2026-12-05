# Cycle 90 — Full-History Clone + Filter Bug Fix

## Summary

- **Date**: Aug 25, 2026
- **DB before**: 1,211 crypto-scout records / 2,491,284 cross-source dedup emails
- **DB after**: 1,221 crypto-scout records / 1,249 crypto-scout emails
- **Repos mined**: bnb-chain/bsc, 0xProject/protocol, aptos-labs/aptos-core (full-history), safe-global/safe-contracts, ripple/rippled, radixdlt/radixdlt-scrypto, hashgraph/hedera-services
- **Fresh candidates**: 187 (87 bnb-bsc, 46 0x, 43 aptos-core, 4 safe-contracts, 2 ripple, 2 radix, 3 hedera)
- **Leads inserted**: 10

## Key Techniques

### Full-History Clone for Large Repos
`git clone --filter=blob:none --no-checkout` surfaces ALL contributors without checking out files. For aptos-core (883 authors), this yielded 275 personal-email authors vs. only 4 at depth-50. The depth-50 clone only captures recent commits' authors — full-history is required for repos with 500+ contributors where the maintainer pool is large and spread across history.

```bash
cd /tmp && rm -rf aptos-core-full && \
  git clone --filter=blob:none --no-checkout https://github.com/aptos-labs/aptos-core /tmp/aptos-core-full && \
  cd /tmp/aptos-core-full && \
  git log --all --format='%an <%ae>' | sort -u | \
  grep -v 'noreply.github.com\|users.noreply\|@qq.com\|721217.xyz' | \
  grep -E '@gmail\.com|@outlook\.com|@protonmail|...' > /tmp/cs83_authors/aptos_labs_aptos-core_full_authors.txt
```

### SKIP_NAMES Reconstruction Bug Fix (cycle86 → cycle90)
The cycle86 pitfall described checking SKIP_NAMES *after* `parse_name` returns, but the single-token handle reconstruction path (`len(parts) == 1`) returns *before* that check. The fix is to place the SKIP_NAMES + PSEUDO_WORDS check at the END of `parse_name()`, after both paths converge. See `scripts/cs_filter_cycle90.py`.

### NFKD Accented Character Fix
`encode('ascii', 'ignore')` without NFKD normalization drops accented characters entirely (e.g., "Ömer" → "mer"). Fix: `unicodedata.normalize('NFKD', first).encode('ascii', 'ignore').decode('ascii')` → "Omer".

## 10 Leads Inserted

| First | Last | Email | Source Repo | Tags |
|-------|------|-------|-------------|------|
| Alex | Mazalov | mazalov@gmail.com | bnb-chain/bsc | crypto, ethereum, defi, developer |
| Alvaro | Sevilla | alvarosevilla95@gmail.com | bnb-chain/bsc | crypto, ethereum, defi, developer |
| Conor | Patrick | conorpp94@gmail.com | bnb-chain/bsc | crypto, ethereum, defi, developer |
| David | Cai | davidcai1993@yahoo.com | bnb-chain/bsc | crypto, ethereum, defi, developer |
| Dylan | Vassallo | dylan.vassallo@hotmail.com | bnb-chain/bsc | crypto, ethereum, defi, developer |
| Agustin | Pane | agustin.pane@gmail.com | 0xProject/protocol | crypto, ethereum, defi, developer |
| Cavan | Flynn | cavan.m.flynn@gmail.com | 0xProject/protocol | crypto, ethereum, defi, developer |
| Chris | Kalani | chriskalani@gmail.com | 0xProject/protocol | crypto, ethereum, defi, developer |
| Keith | Yeung | kungfukeith11@gmail.com | aptos-labs/aptos-core | crypto, aptos, layer1, developer |
| Hamza | Elzarw | hamzaelzarw@gmail.com | hashgraph/hedera-services | crypto, hedera, defi, developer |

## Verification

- Pre-insert: 0 email duplicates (cross-source), 0 name duplicates (cross-source)
- Post-insert: all 10 person+email rows confirmed via JOIN query
- Insertion: single transaction, 10 CTE atomic blocks, `sudo -u postgres psql -f`

## Remaining Reservoirs

| Repo | Est. Clean Remain |
|------|-------------------|
| bnb-chain/bsc | ~80 |
| 0xProject/protocol | ~40 |
| aptos-labs/aptos-core | ~42 |
| safe-global/safe-contracts | ~1 |
| ripple/rippled | ~0 |
| radixdlt/radixdlt-scrypto | ~1 |
| hashgraph/hedera-services | ~2 |
