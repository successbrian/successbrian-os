# Show HN Forex Scout Fixed Script Session — Sep 3, 2026

## Summary
Fixed the Show HN forex scout script (`show_hn_forex_scout_fixed.py`) that had regex errors due to improper escaping in JUNK_EMAIL_PATTERNS. Corrected all regex patterns to use proper single backslashes for escaping dots, and validated with known-good/bad email cases.

## Process
1. Searched Show HN via HN Algolia API for terms: "Show HN forex", "Show HN fx", "Show HN foreign exchange", "Show HN metatrader", "Show HN mt4", "Show HN mt5", "Show HN expert advisor", "Show HN scalping bot", "Show HN algo trading", "Show HN trading strategy".
2. Extracted GitHub repository URLs from Show HN posts (filtered for github.com links).
3. Cloned each repo with `--filter=blob:none --no-checkout` to get full commit history.
4. Extracted contributor emails via `git log --all --format='%an|%ae' --no-merges`.
5. Applied junk email filtering (using corrected patterns) and name inference.
6. Inserted prospects using the exact user-requested DB pattern:
   - `INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','forex-scout',ARRAY['forex'],'new');`
   - `SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;`
   - `INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','forex-scout') ON CONFLICT DO NOTHING;`

## Results
- **139 new forex trader prospects** inserted into `people_unified` database.
- Processed 44 unique GitHub repositories from Show HN.
- Sample prospects: Tomoaki Shikina (tomoaki.shikina@gmail.com), Rohil Surana (rohilsurana96@gmail.com), Arjun Lall (lallarjun@gmail.com), Gaston Avila (avila.gas@gmail.com), Franco Sanllehi (francosanllehi@gmail.com), Zach Blume (zachblume@gmail.com), Sean Reilly (sean@hatchet.run), Kyle Smith (knksmith57@gmail.com), Tyler Kahn (tyler@tylerkahn.org), Jean Baptiste (jean-baptiste@ubble.ai).

## Verification
Verified inserts via DB query showing recent additions with source 'forex-scout' and timestamps within the session.

## Notes
- Show HN remains the primary source after GitHub 2018 windows exhaustion.
- The fixed script avoids the double-backslash pitfall that plagued earlier patch-tool edits.
- All regex patterns now correctly match intended junk domains without false positives.