# October 28, 2026 - Options Trading Scout Cron Learnings

## Key Findings from Session

### Source Viability Assessment
- **Reddit (r/options, r/thetagang)**: 403-blocked at network layer in cron mode - completely dead
- **Twitter/X**: JavaScript-only platform, no individual prospect extraction possible via API/curl
- **YouTube Commenters**: Display names are channel handles (not real names), route through maigret not scout-insert pipeline
- **GitHub Commit Emails**: **Only currently working source** - provides verified real identities with personal email addresses

### Technical Implementation Corrections

#### SQL Insertion Pattern
The user-requested SQL format contained a critical flaw: attempting to reference `ID` as a column value in subsequent statements doesn't work across separate `psql -c` calls.

**Correct Pattern (Transactional):**
```sql
BEGIN;
INSERT INTO people.people (id, first_name, last_name, source, tags, status, primary_email)
VALUES ((SELECT nextval('people.people_id_seq')), 'First', 'Last', 'options-scout', ARRAY['options_trading'], 'new', 'email@domain.com')
RETURNING id;
INSERT INTO people.emails (person_id, email, source)
VALUES (currval('people.people_id_seq'), 'email@domain.com', 'options-scout');
COMMIT;
```

**Incorrect Pattern to Avoid:**
```sql
# These separate calls break ID continuity!
psql -c "INSERT INTO people.people (...) VALUES (...)"
psql -t -A -c "SELECT id FROM people.people WHERE ..."  # Gets wrong ID
psql -c "INSERT INTO people.emails (person_id,email,source) VALUES (ID, ...)"  # ID placeholder invalid
```

#### Harvest Workflow Optimizations for Cron Mode
- Reduced GitHub API calls: 1-2 pages per search (vs 1-3) with shorter timeouts
- Focus on higher-signal repos: minimum 5-10 stars to filter noise
- Hybrid extraction: Try commits API first (fast), only clone for deeper history on high-author repos (>50★)
- Batch processing: Collect 15-20 candidates then insert in single transaction

#### Quality Filtering Standards
Applied enhanced validation based on proven patterns from options-trading-scout cycles:

**Email Validation Blocks:**
- Local hostnames: .local, .lan, .home, .internal, .corp, .router, etc.
- Corporate/bot domains: github.com, google.com, apple.com, microsoft.com, etc.
- QQ-family Chinese emails: 126.com, 56qq.com, qq.com, 163.com (often bot accounts)
- Machine hostnames in domain: detected via technical strings like "macbook", "thinkpad"

**Name Validation Blocks:**
- Single tokens or initials-only names
- Names containing digits
- Handle/brand surnames: academic, university, corporate, trading, solutions, etc.
- Hostname artifacts: orchestrator, orphan-wip, slot-, laptop, macbox, etc.

**Name Recovery Protocol (updated — Users API handle resolution):**
When git name is single-token handle or project-as-author artifact (e.g., "Goyal Group", "philipodonnell", "Pasha Capital"), recover the real name using this priority order:
1. **GitHub Users API** (highest priority): Parse the Atom feed's `<author><name>` to extract the GitHub username, then call `GET /users/{username}` to fetch the profile `name`. Resolves "Goyal Group" → "Gaurav Poddar" from `gauravpoddar80@gmail.com`. Uses core API quota (1 request per unique username, 60/hr unauthenticated). Budget ~40 requests for user lookups per harvest cycle. See `references/users-api-handle-resolution.md`.
2. **Email local-part** (fallback): `john.doe@gmail.com` → John Doe
3. **Git commit name** (only if multi-token and real-name-like)
4. **CamelCase splitting** (use ONLY if email method fails)
Only override when git name is ambiguous (no space present).
Only override when git name is ambiguous (no space present).

### Verification Results from Session
Successfully inserted 5 high-quality options trading prospects:
1. Joaquin Bejar Garcia <jb@taunais.com> (joaquinbejar/OptionStratLib)
2. Chris Sellers <chris@cjdsellers.io> (nautechsystems/nautilus_trader)  
3. liu xie <lshane1985@gmail.com> (liuxie066/options-monitor)
4. Artur Sepp <artursepp@gmail.com> (ArturSepp/VanillaOptionPricers)
5. Vincent Gao <gaobing1230@gmail.com> (ArturSepp/VanillaOptionPricers)

All inserts verified via:
```sql
SELECT p.first_name, p.last_name, e.email 
FROM people.people p 
JOIN people.emails e ON p.id = e.person_id 
WHERE p.source = 'options-scout' 
AND p.id >= [start_id] 
AND p.id <= [end_id];
```

### Recommendations for Future Cycles
1. **Source Focus**: Double down on GitHub commit email harvesting - it's the only proven viable source
2. **Repo Selection**: Prioritize >500★ options/trading repositories for highest yield (per cycle 100 findings)
3. **Tastytrade Ecosystem**: The tastyware/tastytrade + SDK repos proved exceptionally fruitful (6 of 19 leads in cycle 100)
4. **Cron Efficiency**: Limit to 1-2 search pages per angle, 7s sleep between API calls, focus on quality over quantity
5. **Validation Rigor**: Never skip email/name validation - it's what separates signal from noise in GitHub harvesting

## Related References
- See cycle100-notes.md for detailed GitHub search angles that produced 19 net-new prospects
- See cycle99-notes.md for YouTube quota exhaustion context and fallback patterns
- Refer to drain_netnew_reserves.py for proven name/email validation implementations