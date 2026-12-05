# Fresh Run — Aug 29, 2026 (10:14 UTC)

Cron task: "Find 5-10 business owners needing business credit; write to DB."

## Source & script
- **Script:** `scripts/hn_comment_scouter_v3.py` (canonical verified impl; NOT the deprecated `_template.py` — the `verified-implementation-aug29.md` doc is stale on this point).
- **Source:** HN Algolia (comment + story search). Reddit/Twitter remain blocked (403/401 IP-level) — do not re-test.
- **Email pre-load:** `SELECT lower(email) FROM people.emails LIMIT 5000000` → 1,689,971 existing emails loaded for O(1) dedup. **No PSQL timeout today** — the `database-timeout-workaround-aug29.md` workaround was NOT needed; the 120s timeout window held at 1.7M rows.

## Search scope
- 15 HN comment phrases (7 email-invite + 8 founder/business-owner pairs), 200 hits each
- 7 Show HN founder queries (`"show hn"` + founder/bootstrapped/solo/startup/saas/funding/indie)
- GitHub commit-check budget: 45 (core API + search budget respected)

## Results — 7 prospects inserted (target 5–10)

| Person ID | Name | Email | Source |
|-----------|------|-------|--------|
| 276178607 | Peter Fine | peter.fine@recycleye.com | hn-comment |
| 276178608 | Samuel Xu | samuel@knowable.ca | hn-comment |
| 276178609 | Andre Belanger | alexander@hatchet.run | hn-comment (GH name) |
| 276178610 | Sagar Batchu | sagar@speakeasy.com | hn-comment |
| 276178611 | Taylor Wrobel | taywrobel@github.com | hn-comment |
| 276178612 | Michael Gifford | mikeygifford@gmail.com | hn-comment |
| 276178613 | Arnav Praneet | arnav@stpkr.in | hn-comment |

- `people.people`: all 7 rows `source='credit-scout'`, `tags={business_credit,entrepreneur,founder}`, `status='new'`
- `people.emails`: 7 rows linked 1:1 (unique constraint OK), `source='credit-scout'`
- **Count delta:** credit-scout emails 8,156 → 8,163 (exactly +7; zero dupes, zero failures)

## Saturation finding (actionable)
- Comment-phrase yield has declined since the Aug 28 cycle. 15 phrases + 7 Show HN queries produced only **7** candidates (the Aug 29 `verified-implementation` doc claimed 8–12).
- Show HN → GitHub fallback yielded **0 clean candidates** despite 45 GitHub checks — every commit email was a role prefix, a `SKIP_DOMAIN` (ycombinator/amd/intel/etc.), or a bad name.
- **Confirmed:** when comment phrases + Show HN/GitHub fallback are exhausted, stop burning GitHub budget on founder lookups and pivot to **GitHub repo-mining banks** (`credit_scout_github_bank*.py`), which remains the highest-yield vein (see `cycle-aug28-2026.md`: 10 clean Grade-3 inserts from 9 repos).

## Post-insert verification SQL (copy-paste for future crons)
```bash
# people rows
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "SELECT id, first_name, last_name, source, tags, status FROM people.people \
   WHERE source='credit-scout' AND status='new' ORDER BY id DESC LIMIT 10;"

# email link (1:1 check)
psql -h /var/run/postgresql -U successbrian -d people_unified -c \
  "SELECT e.id AS email_id, e.person_id, p.first_name, p.last_name, e.email \
   FROM people.emails e JOIN people.people p ON p.id=e.person_id \
   WHERE p.id BETWEEN <low> AND <high> ORDER BY e.person_id;"

# business_credit tag gate
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \
  "SELECT first_name, last_name, (tags @> ARRAY['business_credit']) AS ok \
   FROM people.people WHERE id BETWEEN <low> AND <high> ORDER BY id;"

# count-delta sanity (should == inserts this run)
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \
  "SELECT count(*) FROM people.emails WHERE source='credit-scout';"
```
Verify count delta == number inserted; verify 1:1 person_id↔email; verify `business_credit` tag present.