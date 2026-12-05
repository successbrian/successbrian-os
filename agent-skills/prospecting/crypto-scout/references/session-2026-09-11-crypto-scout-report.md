Session results: Sep 11 2026 crypto scout run

## Search Results
- Reddit r/CryptoCurrency: 0 person-level data (corporate pages only)
- Reddit r/Bitcoin: 0 person-level data (corporate pages only)
- Twitter/X for crypto developers: 0 usable leads (login wall)
- YouTube crypto channels: 0 emails extracted (JS-rendered)

## Primary Method: GitHub Commit Harvesting

### GitHub Search API queries (5 proven queries):
1. `bitcoin+ethereum+language:go` → 3 repos
2. `bitcoin+ethereum+language:python` → 5 repos  
3. `defi+ethereum+smart+contract` → 180 repos
4. `lightning+network+bitcoin` → 430 repos
5. `bitcoin+language:c` → 18 repos

### Total unique repos after scam filtering: 39

### Repos cloned (depth=50, --filter=blob:none):
- Top repos: lightningnetwork/lnd (8188★), rotki/rotki (4020★), ElementsProject/lightning (3094★), trezor/trezor-firmware (1823★), ACINQ/eclair (1343★)

### Raw leads extracted: 49
- From 15 repos cloned (top 15 by star count)
- 31 valid author|email pairs after quality filtering

### Dedup against existing DB:
- 33 candidate emails already existed in `people.emails`
- 14 net-new prospects identified

### Atomic DB insertion (DO block):
- 9 new people inserted (IDs 290552160–290552168)
- 1 email addition to existing person (Matt Whitlock: added c-lightning@mattwhitlock.name)
- All 9 people tagged `{crypto,developer}`, status `new`, source `crypto-scout`
- 10 email rows total (9 new + 1 added to existing)

### Verification:
```sql
SELECT p.id, p.first_name, p.last_name, p.tags, e.email
FROM people.people p JOIN people.emails e ON e.person_id = p.id
WHERE p.id BETWEEN 290552160 AND 290552168
ORDER BY p.id;
```
All 9 records returned matching person+email pairs.

## Reporting Convention — CRITICAL
- `[SILENT]` is ONLY for runs with genuinely nothing new to report
- Do NOT append `[SILENT]` to a report containing inserted leads
- The delivery system requires exactly `[SILENT]` (nothing else) for suppression
- A report with findings must be delivered in full