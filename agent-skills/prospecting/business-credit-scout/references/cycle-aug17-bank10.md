# Aug 17, 2026 — Cron Session — GitHub Bank #10

## Summary
- **545 leads inserted** from bank #10 (web-analytics / email-marketing-infra / booking-scheduling / fleet-logistics / marketplace / community-publishing / CMS-agencies / file-sync / LMS / wiki / team-chat / modern-CRM repos).
- All **21 repos cloned OK** (0 gone/renamed this cycle).
- **853 unique valid emails** harvested; 545 inserted, 308 skipped (bot/role/junk/duplicate).
- DB total credit-scout: 3126 → 3705 (+579 incl. concurrent; this run's own id range 237775687–237777493 = 545).
- 1 email-insert race fixed post-run (Ayoub Elguendouz `ayoub.elguendouz@gmail.com`, id 237775997 — person inserted but email row conflicted; backfilled manually).

## Bank #10 repos (21, all cloned OK)
Web analytics: `matomo-org/matomo`, `plausible/analytics`, `umami-software/umami`.
Email marketing/infra: `phplist/phplist`, `postalserver/postal`.
Booking/scheduling: `effgarces/BookedScheduler`.
Fleet/logistics: `fleetbase/fleetbase`.
Marketplace: `sharetribe/sharetribe`.
Community/publishing: `discourse/discourse`, `TryGhost/Ghost`.
CMS agencies: `octobercms/october`, `processwire/processwire`, `directus/directus`, `strapi/strapi`.
File sync: `nextcloud/server`, `owncloud/core`.
LMS: `moodle/moodle`.
Wiki/knowledge: `BookStackApp/BookStack`.
Team chat/intranet: `RocketChat/Rocket.Chat`, `humhub/humhub`.
Modern CRM: `twentyhq/twenty`.

## Yield by source (top contributors)
- **moodle/moodle** (8341 author lines) — dominant. Moodle Partners + HE/university + LMS consultancies (catalyst-au.net, catalyst-eu.net, catalyst.net.nz, openlms.net, moodle.com, moodle.org, isb.bayern.de). HE consultants are SMB/independent-consultant prospects but ~40% are `.edu`/university-host emails (correctly filtered by valid_email).
- **nextcloud/server** (14958) — Nextcloud GmbH employees + self-hosters/consultants (0x6d62.eu, tngconsulting.ca, brickfieldlabs.ie).
- **strapi/strapi** (1654), **umami-software/umami** (3129) — agency/freelance devs.

## Quality notes
- `company_first_guard` caught `CompanyName First Last` git-author names (e.g. moodle/catalyst author configs).
- BARE_ROLE additions (`code`,`commits`,`forums`,`issues`,`git`,`build`,`ci`) applied from bank #9 lessons — no `code.commits@`/`forums@` repeats.
- Many corporate-partner domains (moodle.com, nextcloud.com, catalyst-*.net) — employees at LMS/cloud consultancies; accepted per throughput>purity philosophy; downstream MSV/holehe refines.

## New pitfalls / notes
1. **Massive repos are fine at depth=120 + blob:none.** `nextcloud/server` (14958 author lines) and `moodle/moodle` (8341) both cloned + `git log --all --format=%an <%ae>` completed within the 280s/120s timeouts with 6 workers. No need to lower depth for these.
2. **Email-insert race leaves orphan person rows (recurring, low-rate).** 1/545 records (Ayoub Elguendouz) got the person row but the `people.emails` INSERT hit `ON CONFLICT DO NOTHING` (concurrent duplicate). The insert() pre-check `SELECT ... FROM people.emails WHERE lower(email)=...` is not atomic with the follow-up INSERT. Mitigation: after a run, `SELECT p.id FROM people.people p WHERE p.source='credit-scout' AND p.id BETWEEN <min> AND <max> AND NOT EXISTS (SELECT 1 FROM people.emails e WHERE e.person_id=p.id)` and backfill any orphans from the git log.
3. **HE/university email leakage.** moodle's `.edu`-host contributors (uni-bayreuth.de, umontreal.ca, htw-berlin.de, math.ethz.ch, rwth-aachen.de, p.lodz.pl, tu-berlin.de, etc.) are NOT blocked by valid_email because they use country-specific university hosts without a `.edu`/`.ac.uk`/`.ac.in` segment. Consider adding a university-host blocklist (or accept — these are LMS consultants who often also do SMB training-company work). Left accepted this cycle.
