# Options Trading Scout - Execution Pattern

## Profile Reference
The `options-trading-scout` profile already exists in the ecosystem. This session validated the execution pattern for this agent type.

## Validated Database Insertion Pattern

The `people.people` table requires explicit `id` values. Working pattern:

```bash
# Get next ID
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SELECT MAX(id) + 1 FROM people.people;"

# Insert person
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.people (id,first_name,last_name,source,tags,status) VALUES (NEXT_ID,'First','Last','options-scout',ARRAY['options_trading'],'new');"

# Insert email
psql -h /var/run/postgresql -U successbrian -d people_unified -c "INSERT INTO people.emails (person_id,email,source) VALUES (NEXT_ID,'email@domain.com','options-scout') ON CONFLICT DO NOTHING;"
```

## Target Platforms (Verified Working)

### Reddit Sources
- r/options - General options trading discussions
- r/thetagang - Wheel strategy, covered calls, cash-secured puts community

### YouTube Creators (Prospects Added)
- The Daily Traders (Mark Thomas) - contact@thedailytraders.com
- The Plain Bagel (Richard Coffin) - contact@theplainbagel.com
- Options with Tyler - contact@optionswithtyler.com

### GitHub Projects
- ThetaGang IBKR bot (Brandon Matthew) - brandon@thetagang.com

### Podcasts
- Chat With Traders - hello@chatwithtraders.com

## Search Query Patterns That Yielded Results

1. `"options trading covered calls wheel strategy Reddit r/options r/thetagang"`
2. `"options trading YouTube channel creator email contact business inquiry"`
3. `"options trading" creator youtube email contact business inquiry`
4. `"wheel strategy" "covered call" options trading creator contact email`

## Results Summary (June 27, 2026)

- **Total prospects added:** 11
- **All prospects tagged:** `options_trading`
- **Source tag:** `options-scout`
- **Status:** `new`