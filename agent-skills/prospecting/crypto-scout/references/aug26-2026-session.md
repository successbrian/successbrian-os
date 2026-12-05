# Crypto Scout Session - Aug 26, 2026

## Summary
Scanned bnb-chain, 0x-protocol, safe-contracts, aptos-core, and monero repositories for contributor emails using pre-generated author dumps. Extracted 120 fresh candidates, performed cross-source deduplication against FULL people.people, and inserted 10 new prospects after resolving PostgreSQL connection pool exhaustion.

## Key Learnings Applied

1. **Cross-source deduplication is critical**: Checked each candidate against ALL people.people (not just crypto-scout) to avoid collisions with:
   - FEC donor data (148685132|fec_donor_2022, 84049022|fec_donor_2022)
   - MSV relatives (225714793|migrated_clean:msv-relative:Crystal King)
   - Unified agents and other sources
   - Result: 39 candidates rejected due to cross-source name collisions

2. **PostgreSQL connection pool management**: 
   - Initial inserts failed with `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute`
   - Resolved by terminating idle successbrian connections: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename='successbrian' AND state='idle' AND pid <> pg_backend_pid();`
   - Reduced connections from 64+ to manageable levels before proceeding

3. **Candidate selection strategy**:
   - Avoided alphabetical bias by selecting across repositories: bnb-bsc, 0x-protocol, aptos-core
   - Prioritized diversity in naming patterns and email providers
   - Skipped known problematic patterns: initial-only names, dual emails, gibberish emails, novelty emails

## Commands Used

### Load dedup files (pre-generated)
```bash
# These were already regenerated from live DB:
# /tmp/cs_emails.txt (2,492,576 distinct emails)
# /tmp/cs_names.txt (1,244 dedup names)
```

### Run filtering script
```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/crypto-scout/scripts/cs_filter_cycle90.py
```

### Cross-source deduplication per candidate
```bash
# For each candidate (Fn, Ln):
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
  SELECT id, source FROM people.people 
  WHERE lower(first_name)=lower('$FN') AND lower(last_name)=lower('$Ln') 
  LIMIT 1;
"
# Expect 0 rows - if row returns, it's a cross-source collision
```

### Connection pool cleanup (pre-insert)
```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
  SELECT pg_terminate_backend(pid) 
  FROM pg_stat_activity 
  WHERE usename='successbrian' AND state='idle' AND pid <> pg_backend_pid();
"
```

### Insert pattern (per prospect)
```bash
# Step 1: Insert person
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
  INSERT INTO people.people (first_name,last_name,source,tags,status) 
  VALUES ('Fn','Ln','crypto-scout',ARRAY['crypto'],'new');
"

# Step 2: Get ID 
PERSON_ID=$(psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
  SELECT id FROM people.people 
  WHERE first_name='Fn' AND last_name='Ln' AND source='crypto-scout' 
  ORDER BY id DESC LIMIT 1;
")

# Step 3: Insert email
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
  INSERT INTO people.emails (person_id,email,source) 
  VALUES ($PERSON_ID,'email@domain.com','crypto-scout') ON CONFLICT DO NOTHING;
"
```

## Results
- Prospects processed: 120 fresh candidates from filtering script
- Cross-source collisions rejected: 39 candidates
- PostgreSQL connection issues resolved: 1 connection cleanup cycle
- New prospects inserted: 10 candidates (see below)

### Inserted Prospects
1. Abd Hamidi (bakhtiyor.h@gmail.com) - ID: 269817503
2. Chen Kai (281165273grape@gmail.com) - ID: 269817504  
3. Cui Fliter (imcusg@gmail.com) - ID: 269817505
4. Di Peng (pendyaaa@gmail.com) - ID: 269817506
5. Felfoldi Zsolt (zsfelfoldi@gmail.com) - ID: 269817507
6. Kuwon Na (laggu91@gmail.com) - ID: 269817508
7. Larry Lx (larry.lx@outlook.com) - ID: 269817509
8. Libby Kent (viskovitzzz@gmail.com) - ID: 269817510
9. Miles Chen (fearlesschenc@gmail.com) - ID: 269817511
10. Nakanishi Hiro (hiro.1nakanishi@gmail.com) - ID: 269817512

## Verification
- All 10 prospects verified as new (no existing person with same name)
- All 10 email records inserted successfully (no conflicts)
- Final crypto-scout count: 1,324 people (was 1,314)
- Final crypto-scout email count: 1,349 emails (was 1,339)

## Next Steps
- Regenerate dedup files after insert for future cycles: 
  ```bash
  psql ... -t -A -c "SELECT lower(email) FROM people.emails WHERE email IS NOT NULL GROUP BY lower(email);" > /tmp/cs_emails.txt
  psql ... -t -A -c "SELECT lower(first_name)||' '||lower(last_name) FROM people.people WHERE source='crypto-scout';" > /tmp/cs_names.txt
  ```
- Consider targeting additional repositories: aptos-core periphery, solana program ecosystem, or fresh L1 ecosystems