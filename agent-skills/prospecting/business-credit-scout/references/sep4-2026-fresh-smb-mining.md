# Fresh SMB Repo Mining for Business Credit - September 4, 2026

## Overview
When traditional sources (HN comment search, GitHub banks) become saturated, fresh prospect discovery requires mining newly-created SMB repositories via GitHub Search API. This approach targets owner-operated small businesses in underserved verticals.

## Workflow
1. **Discover fresh repos** via GitHub Search API with date-restricted queries
2. **Validate email addresses** from git commits with rigorous filtering
3. **Extract names** from email local-part or git author fields
4. **Apply founder grading** to score prospect quality
5. **Insert into database** with proper deduplication

## Key Search Queries Used
```
small business management system language:python created:>2026-08-15
salon booking app created:>2026-08-10
tutoring management system created:>2026-08-10
clinic management system created:>2026-08-10
contractor crm created:>2026-08-15
freelancer invoice app created:>2026-08-10
small business pos created:>2026-08-10
event booking system created:>2026-08-10
pet care business app created:>2026-08-10
food truck pos created:>2026-08-10
```

## Validation Improvements (vs credit_scout_v3.py)
### Enhanced Email Validation
- **Added `.local` domain rejection**: `domain_l.endswith(('.local', '.lan', '.internal', '.home', '.corp', '.intranet', '.localdomain', '.fritz.box', '.internet'))`
- **Enhanced academic detection**: 
  - Specific: `.ac.in`, `.ac.nz`, `.ac.za` 
  - General pattern: `re.search(r'\.ac\.[a-z]{2}$', domain_l)` (e.g., `.ac.jp`, `.ac.il`)
  - Educational 2LD: `'.ac.' in domain_l or domain_l.startswith('edu.') or domain_l.endswith('.edu.')`
- **Government domain expansion**: `'.gob.' in domain_l or '.gouv.' in domain_l or '.gov.' in domain_l`

### Name Parsing Quality Gates
- Reject consonant-only 2-3 char surnames (initials/abbreviations)
- Reject single-character first names unless in common first names list
- Reject names containing brand/junk/pseudonym tokens
- Validate both first and last name are alphabetic and length-appropriate

## GitHub Clone Strategy
- **Shallow clone**: `--filter=blob:none --depth=100 --single-branch --no-checkout`
- **Work directory**: `/tmp/fresh_credit_scout_v1` (cleaned per run)
- **ThreadPoolExecutor**: max_workers=4 for parallel cloning
- **Timeout**: 90 seconds for clone, 60 seconds for git log

## Email Extraction & Processing
- Parse git log `--format=%an <%ae>` for author name and email
- Validate email with enhanced validation function
- Deduplicate emails across all repos before processing
- Parse names: try email local-part first (firstname.lastname), fall back to git author
- Apply founder grading: 
  - Grade 3: surname in email domain
  - Grade 2: personal email provider + name in local-part
  - Grade 1: non-corporate email or name in domain
- Only process prospects with grade ≥ 1

## Database Operations
For each valid prospect:
1. **Check existence**: `SELECT 1 FROM people.emails WHERE lower(email) = ? LIMIT 1`
2. **Insert person**: 
   ```sql
   INSERT INTO people.people (first_name,last_name,source,tags,status,created_date)
   VALUES (?,?, 'credit-scout',ARRAY['business_credit'],'new',NOW())
   ```
3. **Get person ID**: `SELECT id FROM people.people WHERE first_name=? AND last_name=? AND source='credit-scout' ORDER BY id DESC LIMIT 1`
4. **Insert email**: 
   ```sql
   INSERT INTO people.emails (person_id,email,source) 
   VALUES (?,?,'credit-scout') ON CONFLICT DO NOTHING
   ```

## Bad Data Cleanup Procedure
When invalid prospects are accidentally inserted (e.g., `.local` domains, academic emails):
1. **Find associated tasks**: `SELECT id FROM people.tasks WHERE person_id IN (...)`
2. **Delete tasks**: `DELETE FROM people.tasks WHERE person_id IN (...)`
3. **Delete emails**: `DELETE FROM people.emails WHERE person_id IN (...)`
4. **Delete person**: `DELETE FROM people.people WHERE id IN (...)`
*(Order matters due to foreign key constraints)*

## Results - September 4, 2026 Run
- **Repos discovered**: 103 unique SMB repositories from GitHub Search API
- **Total unique valid emails**: 84 (after validation filtering)
- **Founder-grade candidates (not in DB)**: 22
- **Successfully inserted**: 19 prospects (after filtering 3 low-quality)
- **Quality breakdown**:
  - Grade 2: 7 prospects (personal email provider + name match)
  - Grade 1: 12 prospects (valid non-corporate/non-academic email)
- **Top sectors**: clinic management, salon booking, tutoring systems, POS/invoicing, appointment booking

## Sample High-Quality Prospects
| ID | Name | Email | Source Repo | Grade |
|----|------|-------|-------------|-------|
| 288602138 | Akshit Agarwal | a.04agarwal@gmail.com | akshit397a/ClinicFlow | 2 |
| 288602139 | Kevin Ronn | kevin.ronn@outlook.com | Kevin-Ronn/open-salon | 2 |
| 288602140 | Mauricio Prym | mauricio.prym@gmail.com | mauricioprym-source/all-day-financial-builders | 2 |
| 288602141 | Pabasara Nisha | pabasara.nisha@gmail.com | nishadiyapage/Sunrise_Dental_Clinic | 2 |
| 288602142 | Sabudin Gusani | sabudin_gusani@hotmail.com | sabudingusani-prog/salon-booking-app | 2 |
| 288602143 | Sridevi Dhas | sridevi.dhas@gmail.com | roshinsthomas/clinic-management-system | 2 |
| 288602144 | Travas Vanja | travas.vanja@gmail.com | TravasVanja/BookingApp | 2 |
| 288602145 | Abdul Ahmad | abdulmoueedahmad@gmail.com | abdul15x/clinic-management-system | 1 |
| 288602146 | Abhishek Jadli | abhishekjadli5@gmail.com | abhijadli/In-house-POS-small-business | 1 |
| 288602147 | Alishba Naeem | alishbanaeem185@gmail.com | lishay7890/Events-Booking-System | 1 |

## Recommendations
1. **Run frequency**: Weekly for fresh prospect discovery (repos don't recycle quickly enough for daily)
2. **Query rotation**: Maintain list of 10-15 fresh SMB vertical queries, rotate to avoid re-mining same repos
3. **Validation monitoring**: Track rejection reasons to tune filters (academic vs corporate vs bot)
4. **Vertical expansion**: Add emerging service verticals (AI agent booking, automation services, etc.)
5. **Hybrid approach**: Combine with monthly GitHub bank runs for deeper historical coverage

## Files
- Discovery script: `/tmp/fresh_credit_scout.py` (contains all logic above)
- Reference: credit_scout_v3.py (shared validation/name-parsing functions)