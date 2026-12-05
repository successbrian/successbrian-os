# Manual Verification Approach for Business Credit Scout (Sep 2026)

## Overview
When automated GitHub clone scripts fail due to network issues, authentication problems, or excessive filtering, a manual verification approach can yield reliable business credit prospects.

## Common Issues with Automated Scripts
1. **Network/auth failures**: `fatal: could not read Username for 'https://github.com': No such device or address`
2. **Over-filtering**: Valid prospects filtered out by:
   - Duplicate email checks (same email across multiple repos)
   - Name parsing failures (usernames instead of real names)
   - Corporate/educational domain blocks
   - Noreply email filters (users.noreply.github.com)

## Manual Verification Workflow
1. **Select target repositories** from script definitions (e.g., scout_credit_clone22.py)
2. **Clone individually** with reliable parameters:
   ```bash
   timeout 10 git clone --quiet --filter=blob:none --depth 100 --single-branch --no-checkout https://github.com/OWNER/REPO.git /tmp/temp_repo
   ```
3. **Extract committer information**:
   ```bash
   cd /tmp/temp_repo && git log --format="%an|%ae" | head -5
   ```
4. **Validate email format** (filter out noreply, invalid formats)
5. **Check DB for existing emails**:
   ```bash
   psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT 1 FROM people.emails WHERE lower(email) = lower('email@example.com');"
   ```
6. **Insert new prospects** using prescribed SQL format:
   ```sql
   INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','credit-scout',ARRAY['business_credit'],'new') RETURNING id;
   INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','credit-scout') ON CONFLICT DO NOTHING;
   ```

## Effective Repository Types (Sep 2026)
- Law firms: `lawprosystem`, `Kai-Law-Firm`
- Medical clinics: `royalmed-medical-clinic`, `connectph-clinic-management-system`
- Vehicle rental: `vehicle-rental-platform`
- Laundromat management: `Luku-Safi-Laundromat-Management-System`
- Event planning: `eventflow-event-management-system`
- Restaurant booking: `openresto`
- Photography studios: `photohunt-v2`
- Music schools: `panorama-music`, `music-school-ms-django`
- Tutoring centers: `tutor-erp`
- Auto dealers: `PARK-Auto-Dealer-Management-System`
- Barbershops: `barbersystem`, `barbershop-webapp`
- Fitness studios: `Flexfit-studio`

## Name Parsing Guidelines
- Accept formats: "First Last <email@domain.com>" or "username <email@domain.com>" (when username parses to reasonable name)
- Reject formats: "Service Name <email@domain.com>", "Admin <email@domain.com>", usernames without clear first/last name patterns
- Handle middle names/initials: Use first + last token when 3+ parts (email can hint at correct order)
- Corporate detection: Block emails from known corporate domains (see skill's CORPORATE_DOMAINS set)

## Success Metrics
- Manual approach yields higher success rate per repository when automated scripts fail
- Better control over validation criteria
- Enables targeting specific verticals missed by broad searches
- Typical yield: 1-2 quality prospects per 5 verified repositories

## Related Files
- Refer to core skill for database schema, validation functions, and insert procedures
- See individual clone scripts for repository lists by vertical