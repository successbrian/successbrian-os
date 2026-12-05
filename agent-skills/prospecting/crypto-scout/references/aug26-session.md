# Crypto Scout Session - Aug 26, 2026

## Summary
Scanned Bitcoin Core, go-ethereum, and LND repositories for contributor emails.
Extracted 9 unique prospects with names and emails, inserted into people_unified.

## Commands Used

### Clone repos (depth 100)
```bash
git clone --depth 100 https://github.com/bitcoin/bitcoin.git
git clone --depth 100 https://github.com/ethereum/go-ethereum.git
git clone --depth 100 https://github.com/lightningnetwork/lnd.git
```

### Extract valid contributor emails (exclude bots, empty names)
```bash
# Example for bitcoin repo
cd bitcoin
git log --pretty=format:"%an||%ae" | \
  grep -v '^||' | \
  grep -v '||$' | \
  grep -v "noreply.github.com" | \
  grep -v "@users.noreply.github.com" | \
  grep -v "github@" | \
  grep -v "@721217.xyz" | \
  sort -u > /tmp/bitcoin_good.txt
```

### Parse name and email
Each line: `Name||email@example.com`
Split on `||` to get first/last name (first token as first name, rest as last name?).
For simplicity, used first token as first name, second token as last name (if multiple tokens, last name may be empty).

### Insert into PostgreSQL
For each prospect:
1. Insert person record:
   ```sql
   INSERT INTO people.people (first_name,last_name,source,tags,status)
   VALUES ('Fn','Ln','crypto-scout',ARRAY['crypto'],'new');
   ```
2. Get inserted ID:
   ```sql
   SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;
   ```
3. Insert email record (ignore duplicates):
   ```sql
   INSERT INTO people.emails (person_id,email,source)
   VALUES (ID,'e','crypto-scout') ON CONFLICT DO NOTHING;
   ```

## Results
- Prospects inserted: Aaron Clauson, Greg Sanders, Lőrinc, Barnabas Busa, Geunhwa Jeong, Vivek Singh Solanki, Alex Akselrod, Boris Nagaev, Calvin Zachman.
- New person records: 9
- New email records: 6 (3 duplicates skipped due to existing emails from prior runs)

## Lessons Learned
- Filter out noise: merge-script bots, no-reply addresses, placeholder domains.
- Some contributors have multiple emails (e.g., Aaron Clauson had two); both can be captured.
- Last names may be missing for some contributors (e.g., Lőrinc only had first name); store empty last name.
- Use `ON CONFLICT DO NOTHING` on emails to avoid duplicates when re-running.
- IDs may appear non-sequential due to prior inserts; rely on returned ID from SELECT.

## Future Improvements
- Automate extraction with a script that outputs CSV for bulk insertion.
- Consider scraping YouTube channels for crypto influencers as fallback.
- Track source repo per prospect for provenance.