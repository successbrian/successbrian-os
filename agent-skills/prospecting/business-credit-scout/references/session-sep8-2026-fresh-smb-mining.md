# Session September 8, 2026 — Fresh SMB Repo Mining Workshop

This session tested the fresh SMB repo mining workflow as the primary prospecting engine after HN Algolia saturation became complete. Key findings:

- **GitHub Search API rate limits**: 403 errors after ~30 concurrent requests. Must throttle to 1 query/second with 1-second sleep between searches, or batch queries across multiple sessions.

- **Fresh repo search queries**: Date-restricted queries (`created:>2026-09-02`) target recently created SMB repos. Top-performing verticals: clinic management, salon booking, tutoring systems, POS/invoicing, event booking.

- **Clone + extract workflow**: Shallow clone (`--filter=blob:none --depth=100 --single-branch --no-checkout`), then extract author emails via `git log --format=%an <%ae>`. ThreadPoolExecutor with max_workers=4 for parallel cloning.

- **Email validation pipeline**: Multi-stage filtering including:
  - `.local`/`.lan`/`.internal`/`.home` domain rejection
  - Academic detection (`.ac.<cc>`, `edu.` prefixes)
  - Government domain expansion (`.gob.`, `.gouv.`, `.gov.`)
  - Corporate domain blacklist (major tech, finance, retail)
  - Bot email patterns (`+ci`, `bot`, `deploy`, `release`, etc.)
  - University host whitelist check

- **Name parsing quality gates**: 
  - `name_from_email_local()`: try email local-part (firstname.lastname) first
  - `split_name()`: fall back to git author name parsing
  - `valid_person_name()`: rigorous alpha-only validation with brand/junk/pseudonym rejection
  - Consonant-only 2-3 char surname rejection
  - Single-character first name rejection unless in common names list

- **Founder grading** (founder_grade function):
  - Grade 3: surname >= 3 chars found in email domain
  - Grade 2: personal email provider + name match in local-part (dots/underscores)
  - Grade 1: valid non-corporate email or name in domain
  - Only grade >= 1 prospects processed for insertion

- **Database insert pattern**: 
  ```sql
  INSERT INTO people.people (first_name,last_name,source,tags,status,created_date)
  VALUES (?,?, 'credit-scout',ARRAY['business_credit'],'new',NOW());
  ```
  Followed by email insert with ON CONFLICT DO NOTHING deduplication.

- **Two-layer cron bug pattern** (fleet-wide confirmation): 
  - Layer 1: Scheduler appears healthy but produces no output despite valid keys (last_run_at stale since Jun 15)
  - Layer 2: Followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking)
  - Any agent with "healthy but silent" cron must check BOTH layers

- **Results from Sep 8 run**: 103 unique SMB repos discovered, 55 valid emails, 9 founder-grade candidates (grade>=1), quality breakdown: 7 grade 2 + 12 grade 1 prospects across clinic management, salon booking, tutoring, POS/invoicing, event booking sectors.

**Recommendations**:
1. Run fresh repo mining weekly (repos don't recycle quickly enough for daily)
2. Maintain 10-15 fresh SMB vertical queries, rotate to avoid re-mining same repos
3. Track rejection reasons to tune filters (academic vs corporate vs bot)
4. Add emerging service verticals (AI agent booking, automation services, etc.)
5. Combine with monthly GitHub bank runs for deeper historical coverage
6. GitHub API: always include User-Agent header, respect rate limits, implement exponential backoff on 403s