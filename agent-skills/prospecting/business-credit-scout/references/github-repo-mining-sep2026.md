# GitHub Repo Mining for Business Credit Prospecting — Sep 2026

## Workflow

1. **Search GitHub** for repos in target verticals using queries like `"property management"`, `"home inspection"`, `"window cleaning"`, `"mobile car detailing"`, `"small business SaaS"`.

2. **Clone repos shallow** (blobless, depth 1) to extract commit authors and emails:
   ```bash
   git clone --filter=blob:none --depth 1 https://github.com/{owner}/{repo}.git /tmp/bc_test_{repo_safe}
   git -C /tmp/bc_test_{repo_safe} log --format=%an|%ae
   ```

3. **Validate prospects**:
   - **Name**: Must be a real 2-part human name (first + last, both starting with uppercase letter)
   - **Email**: Must pass validation:
     - Not a noreply/github.com email (`users.noreply.github.com`)
     - Local part must not start with a digit
     - Domain must not be a startup TLD (`.ai`, `.io`, `.dev`, `.app`, `.tech`, `.co`, `.gg`, `.xyz`, `.vc`)
     - Domain must not be in `CORPORATE_DOMAINS` list
     - Must not be in `BAD_EMAIL_DOMS` or contain `BAD_EMAIL_SUBSTR`
   - **Domain check**: `gmail.com`, `outlook.com`, `yahoo.com`, and personal domains are acceptable; `.se`, `.ovh`, and other personal domains are valid

4. **Insert into DB** using the standard pattern:
   ```sql
   INSERT INTO people.people (first_name, last_name, source, tags, status)
   VALUES ('Fn', 'Ln', 'credit-scout', ARRAY['business_credit'], 'new');
   INSERT INTO people.emails (person_id, email, source)
   VALUES (ID, 'email', 'credit-scout') ON CONFLICT DO NOTHING;
   ```

## Prospects Found (Sep 5, 2026)

| Name | Email | Vertical |
|------|-------|----------|
| Henry Tackie | henrytackie09@gmail.com | General small business |
| Chris Whaley | ccwhaley@gmail.com | Property management |
| Dawn Mathews | dawnmathewsjohn@gmail.com | Home care / Electronic home care management |
| Jacob Marinko | jacob@willow.se | Mycelium-for-Obsidian (property management SaaS) |
| Mandeep Singh | mesingh90@gmail.com | General small business |

## Quality Guards Confirmed Working

- **Two-part name gate**: `is_real_name()` rejects single-word names, brand names, and names with non-name tokens in either position
- **Email validation**: Digit-start local part rejected, noreply/github.com rejected, startup TLDs rejected
- **Corporate domain filter**: Broad corporate domain blocklist prevents employee emails from being inserted
- **EDU/Gov filter**: Academic and government domains properly blocked
- **Two-layer cron bug awareness**: When running credit-scout cron, must check BOTH layers: (1) scheduler health despite healthy gateway, AND (2) job logic querying correct tables (people.email_tracking vs lead_scraper.email_events)

## Key Learnings

- **Deep-cut vertical rotation works**: Searching niche verticals (property management, home inspection, window cleaning, mobile car detailing) yielded fresh prospects not found in exhausted buckets
- **Repo clone depth matters**: Depth 1 (single branch, blobless) is fast enough and avoids large repo download issues
- **Email local-part digit check**: Emails starting with digit (e.g., `08.essays.update@icloud.com`) are likely throwaway/spam commits — always reject
- **.noreply.github.com guard**: Critical to filter out — these are GitHub-generated emails, not real person contacts
- **Two-layer cron bug**: Affects all cron-reliant agents; when a job appears healthy but silent, check both the scheduler layer and the job's table queries before escalating

## References

- `references/business-credit-scout/` — Original skill with clone scripts and quality guards
- `references/github-repo-mining-sep2026.md` — GitHub repo mining workflow, prospects found, and quality guards confirmed (this session)
- `skills/prospecting/business-credit-scout/` — Full skill directory
- `SOUL.md` — Altair soul documentation (two-layer cron bug pattern)