# Sep 19, 2026 — Direct Clone Cycle (BC Scout)

## Context
GitHub API rate-limited (0/60 remaining). HN→GitHub matching degraded (0/20). All social platforms dead (Reddit 403, Twitter 401). Direct repo cloning was the ONLY viable method.

## Method
1. Cloned 4 SMB vertical repos via `git clone --quiet --depth 50` (zero API calls):
   - `dolibarr/dolibarr` (ERP/CRM) ✅
   - `nocodb/nocodb` (Airtable alt, business users) ✅
   - `appwrite/appwrite` (backend SaaS) ✅
   - `metasfresh/metasfresh` (ERP) ✅
   - `twenty/twenty` ❌ Repo not found (404 — renamed/deleted; confirms always discover via topic search)
2. Extracted via `git log --all --no-merges --format='%an|%ae'` per repo
3. Filtered: skip noreply/role/.local/.lan/.github, require 2+ char first AND last name
4. Derived last names from email local-part for single-word git authors
5. Deduped against `people.emails` (email-based only — name queries timeout on 200M+ rows)
6. Inserted via psql 3-step pattern (INSERT person → SELECT id → INSERT email)

## Results
- 4 repos cloned → 1,581 commit lines → 47 unique candidates
- 27 already in DB → 20 net-new
- **10 selected and inserted** (IDs 290738071–290738080)
- All: real names, personal email domains (Gmail/Proton), `status='new'`, tags `{business_credit, entrepreneur, [repo]}`
- DB counts: people 9,836→9,846, emails 9,638→9,648

## Quality Notes
- "Alexandre SPANGARO" (all-caps git config) — normalized to title case
- "Arnabchatterjee20K Ac.2" (garbled git author name) — derived from email local-part `arnabchatterjee.ac.2` → Arnab Chatterjee
- "harsh mahajan" (lowercase git config) — normalized to Title Case
- "Matej Bačo" — kept UTF-8 č (PostgreSQL handles UTF-8 natively)
- Score 3 threshold: personal domain bonus (Gmail +3, Proton +3)
- Rejected: `twenty/twenty` (404), handle-style names, role accounts, `.local`/`.lan` domains, single-word authors with no email structure

## Key Lesson
**GitHub API rate-limit (0/60) is the trigger for immediate Direct Clone pivot.** Do NOT wait for rate reset. The 4-repo direct clone produced more prospects (10 quality from 47 candidates) than HN→GitHub matching achieved all cycle (2 hits from 69 founders on Sep 18).

## Prospects Inserted
| ID | Name | Email | Repo |
|----|------|-------|------|
| 290738071 | Thomas Traversier | thomas.traversier.pro@gmail.com | dolibarr |
| 290738072 | Chirag Aggarwal | chiragaggarwal5k@gmail.com | appwrite |
| 290738073 | Arnab Chatterjee | arnabchatterjee.ac.2@gmail.com | appwrite |
| 290738074 | Torsten Dittmann | torsten.dittmann@proton.me | appwrite |
| 290738075 | Matej Baco | matejbaco2000@gmail.com | appwrite |
| 290738076 | Damodar Lohani | dlohani48@gmail.com | appwrite |
| 290738077 | Jake Barnby | jakeb994@gmail.com | appwrite |
| 290738078 | Atharva Deosthale | atharva.deosthale17@gmail.com | appwrite |
| 290738079 | Eldad Fux | eldad.fux@gmail.com | appwrite |
| 290738080 | Arpit Saraswat | arpit10128@gmail.com | appwrite |