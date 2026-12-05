# Crypto Scout — Sep 11 2026 Session Reference

## Run Context
- DB crypto-scout count before run: 2869
- DB max person id before run: 290551457
- GitHub API rate limits at start: core 60/60, search 10/10 (fresh)

## Proven GitHub Search API Queries (Sep 11 2026)
These 5 queries returned fresh, non-scam repos:
1. `bitcoin+ethereum+language:go` → 3 repos
2. `bitcoin+ethereum+language:python` → 5 repos
3. `defi+ethereum+smart+contract` → 180 repos
4. `lightning+network+bitcoin` → 430 repos
5. `bitcoin+language:c` → 18 repos

Total unique repos after scam filtering: 34

## SCAM_WORDS Blocklist Validation
The blocklist correctly filtered scam repos from search results. Confirmed removals:
- `Cryptoaj-hack/DFDTOKEN` (from bitcoin+ethereum+language:go)
- `THETRIPOL89/miner` (from bitcoin+ethereum+language:python)
- `topsecretagent007/smart-contract-web3-projects` (from defi+ethereum+smart+contract)
- `tobysharp/hornet` (from bitcoin+language:c)

Recommended blocklist terms: `drain, fake, flash, scalper, sniper, lp-bot, fake-balance, checker, sender, tonkeeper, robinhood, polymarket, usdt, trx, flashloan, ai-trade-bot, crypto-bot, trading-bot, bot, airdropper`

## High-Yield Repos Cloned (depth=50)
Sorted by star count, top 15 cloned with `git clone --quiet --filter=blob:none --no-checkout --depth=50`:

| Repo | Stars | Valid authors found |
|------|-------|--------------------|
| frankiefab100/Blockchain-Development-Resources | 1571 | 2 |
| jamaljsr/polar | 858 | 2 |
| 21isenough/LightningATM | 340 | 4 |
| horizontalsystems/ethereum-kit-ios | 172 | 0 |
| boltcard/boltcard | 127 | 6 |
| toneloc/stable-channels | 124 | 1 |
| horizontalsystems/ethereum-kit-android | 118 | 0 |
| bitcointranscripts/bitcointranscripts | 109 | 3 |
| AbdelStark/bitcoin-mcp | 76 | 3 |
| altangent/lnd-explorer | 53 | 1 |
| igreshev/lightning-roulette | 53 | 1 |
| nirholas/UCAI | 36 | 0 |
| lnfuzz/smite | 27 | 6 |
| using-system/LightningPay | 22 | 1 |
| fischlerben/Natural-Language-Processing-Crypto | 14 | 1 |

Total raw candidates: 31 valid authors across 15 repos

## Dedup Pattern (Verified Working)
Query existing emails in a single indexed lookup:
```sql
SELECT email FROM people.emails WHERE lower(email) IN ('email1','email2',...);
```
- 31 candidate emails checked
- 14 already existed in DB
- 17 net-new prospects identified

## Insert Pattern (Verified Working)
DO block with atomic person+email insertion, using `nextval('people.people_id_seq')` for id, `ARRAY['crypto','developer']` tags, `status='new'`, and `primary_email` set on the person row:

```sql
DO $$
DECLARE
    pid INTEGER;
    leads TEXT[][] := ARRAY[
        ARRAY['FirstName','LastName','email@domain.com','repo/full_name'],
        ...
    ];
    i INTEGER;
BEGIN
    FOR i IN 1..array_length(leads, 1) LOOP
        SELECT id INTO pid FROM people.people
        WHERE first_name = leads[i][1]
          AND last_name = leads[i][2]
          AND source = 'crypto-scout'
        LIMIT 1;

        IF pid IS NULL THEN
            INSERT INTO people.people (id, first_name, last_name, source, tags, status, primary_email, extra_data)
            VALUES ((SELECT nextval('people.people_id_seq')), leads[i][1], leads[i][2], 'crypto-scout',
                    ARRAY['crypto','developer'], 'new', leads[i][3],
                    json_build_object('repo', leads[i][4]))
            RETURNING id INTO pid;
        END IF;

        INSERT INTO people.emails (person_id, email, source)
        VALUES (pid, leads[i][3], 'crypto-scout')
        ON CONFLICT DO NOTHING;
    END LOOP;
END $$;
```

## Verification Pattern (Verified Working)
After insertion, confirm BOTH person and email rows via JOIN:
```sql
SELECT p.id, p.first_name, p.last_name, p.tags, e.email
FROM people.people p JOIN people.emails e ON e.person_id = p.id
WHERE p.id >= {min_inserted_id} AND p.id <= {max_inserted_id}
ORDER BY p.id;
```
All 10 inserted records returned matching person+email pairs.

## Results
- 10 net-new prospects inserted (DB IDs 290551481–290551490)
- All have verified emails from public git commits
- All tagged `['crypto','developer']`, status `new`
- 7 additional net-new contacts remain in reservoir for next cycle

## Notes
- `--depth=50` matched the sweet spot: fast clones, good yield
- Repos with 0 valid authors at depth 50 (horizontalsystems/ethereum-kit-ios, horizontalsystems/ethereum-kit-android, nirholas/UCAI) are candidates for deeper re-mine (depth 200+) if the niche needs more volume
- Boltcard/boltcard was the highest-yield repo per clone (6 valid authors from a 127★ repo)