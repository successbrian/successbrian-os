# Crypto Scout Sep 19 2026 — GitHub Harvest Lessons

## Session Summary
614 raw candidates from 5 repo direct-clones → 144 named+validated → 17 net-new quality leads.

## Repos Cloned (Direct Clone, Zero API)
| Repo | Authors | Ecosystem |
|------|---------|-----------|
| blockscout/blockscout | 261 | Blockchain explorer |
| trustwallet/wallet-core | 211 | Multi-chain wallet |
| radixdlt/radixdlt-scrypto | 102 | Radix DeFi |
| flashbots/mev-inspect-py | 30 | MEV/analytics |
| team-exor/eiquidus | 10 | Block explorer |

## Key Findings

### Plus-Addressing Must Be Rejected
david+github@radixdlt.com type emails are NOT personal inboxes — they're routing aliases. Existing grep patterns didn't catch these. Fix: reject any email with + in local part. Patched into skill SKILL.md.

### Company Domain Scoring (Verified High-Yield)
For crypto prospecting, these domains scored highest for quality inserts:
- +4 company domain: trustwallet.com, binance.com, radixdlt.com, consensys.net, blockscout.com
- Personal domains (gmail, outlook) still valid but lower priority

### Diacritic Handling — Parse Then Normalize
NFKD normalization BEFORE name parsing strips diacritics from registered names (e.g., "Clément Doumergue" → "Clment Doumergue"). Fix: Parse raw name first, validate, THEN normalize only for dedup comparison. Already documented in skill pitfall "Diacritics stripped prematurely (Sep 19)."

### Within-Run Email Dedup Is Mandatory
First-pass script inserted 10 leads but 3 were duplicates/garbage due to no within-run email dedup. Second-pass added seen_emails set to skip duplicates within the same run. Lesson: Even with DB-level dedup, dedup within a single run prevents duplicate person records from the same repo set.

## Garbage Inserted and Cleaned
1. "Clment Doom Doumergue" — diacritic stripped, duplicate of Clement Doumergue → deleted
2. david+github@radixdlt.com — plus-addressing, not real email → deleted
3. "tom goriunov" — lowercase name, fixed to "Tom Goriunov"

## Verified Insert Pattern
Use psycopg2.connect(host='/var/run/postgresql', user='successbrian', dbname='people_unified') — NOT localhost. The localhost connection silently fails in cron.
