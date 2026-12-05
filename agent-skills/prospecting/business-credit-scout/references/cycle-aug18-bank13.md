# Aug 18, 2026 — Cron Session #2 — GitHub Bank #13

## Summary
- **346 leads inserted** (335 net new after 11 junk marked `rejected`) from bank #13
  (Main Street / local-service SMB + fresh SaaS: restaurant POS, helpdesk, SMB
  accounting, personal finance, grocery ERP, modern CRM, inventory, HR, headless
  commerce, scheduling/booking, church, nonprofit CRM, community Q&A, survey,
  personal CRM, automation).
- **21 of 24 repos cloned OK**; 3 gone/renamed (auth-prompt): `easyappointments/
  easyappointments`, `civicrm/civicrm`, `monica-hq/monica` — retire these.
- **957 unique valid emails** harvested; 346 inserted, 611 skipped (bot/role/junk/dup).
- DB total credit-scout: 4206 → 4552 (id range 238052495–238052855).

## Bank #13 repos (24, 21 cloned OK)
Restaurant POS: `opensourcepos/opensourcepos` (300 — depth-capped).
Helpdesk/MSP: `osTicket/osTicket` (8708), `zammad/zammad` (300), `freescout-helpdesk/
freescout` (2371).
SMB accounting: `akaunting/akaunting` (1306), `frappe/books` (1788), `gnucash/gnucash`
(2736).
Personal finance: `firefly-iii/firefly-iii` (3098).
Grocery/home ERP + inventory: `grocy/grocy` (301), `partkeepr/PartKeepr` (1354).
CRM: `twentyhq/twenty` (300), `krayin/laravel-crm` (3463).
HR: `frappe/hrms` (4942).
Headless commerce: `shuup/shuup` (910), `vendure-ecommerce/vendure` (1348),
`medusajs/medusa` (300).
Scheduling/booking: `calcom/cal.com` (300), `easyappointments/easyappointments` (GONE).
Church/nonprofit: `ChurchCRM/CRM` (355), `civicrm/civicrm` (GONE).
Community Q&A: `answerdev/answer` (4661).
Survey/forms: `formbricks/formbricks` (300).
Personal CRM: `monica-hq/monica` (GONE).
Automation: `huginn/huginn` (1297).

## Yield by source (top contributors)
- **gnucash/gnucash** (2736) — the highest-yield repo this cycle (many EU personal
  finance devs: German/Dutch/Danish/Norwegian/French contributors).
- **osTicket/osTicket** (8708) — MSP/SMB IT helpdesk (Peter Rotich founder surfaced).
- **answerdev/answer** (4661) — community owners / niche publishers.
- **frappe/hrms** (4942) — HR/people-ops (staffing, SMB HR).
- **firefly-iii** (3098) — personal/small-biz finance (founder-adjacent solopreneurs).
- **shuup/shuup** (910) — e-commerce (shuup.com team + freelancers).

## Founder/owner-grade leads surfaced
- `Peter Rotich` (osTicket founder, protich@gmail.com)
- `James Roller` (getbuilt.com — construction tech, james.roller@getbuilt.com)
- `Hai Wang` (Chatopera founder, hai@chatopera.com)
- `David Höck` (vendure.io, david@vendure.io)

## Junk caught post-insert (11 marked `rejected`)
- `Localizer Russian` (localizer_in_russian@protonmail.com) — translation role alias.
- `Work Abelardhana` (work.abelardhana@gmail.com) — "Work" junk first name.
- `Bruce Wayne` (konapala.pawan.kumar@gmail.com) — Batman pseudonym display name
  (real name is Pawan Kumar Konapala; name/email mismatch).
- `Tgol Mgol` (tgolmgol@gmail.com) — garbage split.
- `Ral Hole` (ral-hole@outlook.com) — "Hole" junk surname.
- `Ytx Cash` (ytx.cash@gmail.com) — "Ytx" initialism (passed 'y'=vowel gate) + "Cash" junk.
- `Zdpo Ster` (zdposter@gmail.com) — "Zdpo" garbage first name.
- `Udo Pton` (udopton@gmail.com) — "Pton" garbage prefix-split surname.
- `Ferris Chi` (ferris.chi@mail.utoronto.ca) — university domain (utoronto.ca).
- `Jan Ernsting` (j.ernsting@uni-muenster.de) — university domain (uni-muenster.de).
- `Harshith Kumar` (23210101999@uudoon.in) — university domain (uudoon.in).

## Changes applied
1. **Bank #13 script adds `FIRST_NAME_VOWEL` gate** — reject consonant-only 3+ char
   first names (bank #12 "Tky" leak). NOTE: counting 'y' as a vowel let `Ytx` slip —
   initialisms ending in 'y' still need watching.
2. **`BARE_EMAIL_LOCAL` extended**: scripty, nightly, jenkins, buildbot, l10n
   (automation/CI account local parts).
3. **`depth=300`** (bank #12 used 120) — mid-size repos yield more committers.

## New pitfalls / notes
1. **Weblate/translation-alias emails are a real leak vector.** `pere-weblate@hungry.com`,
   `wablate@lorang.net` (=weblate), `hwlate@joeruut.com` (=weblate), `sahtor.weblate@
   sahtor.net`, `yasuakit+weblate@gmail.com`, `weblate.simon@arlott.org`,
   `weblate@jandemor.com`, `geza.openstreetmap@reallymymail.com` all slipped through —
   `weblate` is NOT in `BARE_EMAIL_LOCAL`/`BOT_LOCAL_SUFFIX`. These are translation-
   platform aliases, not primary contact emails. Add `weblate`, `wablate`, `hwlate`,
   `localizer` (and substring check for `weblate`) to bot/role detection.
2. **Foreign university domains keep slipping.** `mail.utoronto.ca`, `uni-muenster.de`,
   `uudoon.in` are university/student addresses not caught by the `.edu`/`.ac.uk`/
   `.ubc.ca` blocks. Consider blocking `.ac.` / `uni-` / `u-` / `.edu.` segments and a
   watchlist of known university hosts (utoronto.ca, uni-muenster.de, etc.).
3. **Pseudonym git-author display names** (`Bruce Wayne`) pass `valid_person_name`
   (both parts are real-ish words). The email local part (`konapala.pawan.kumar`)
   disagrees with the display name. When the git name's surname has zero connection to
   the email local part/domain, flag it (reuse the name-mismatch check idea).
4. **`'y'`-as-vowel false-pass on 3-char initialisms (`Ytx`) — FIXED.** The first
   version of `first_name_vowel_ok` counted `'y'` as a vowel, so `Tky`/`Ytx` would
   still pass (caught by the post-run ad-hoc verification, NOT by manual review).
   Fixed to count `aeiou` only; tradeoff: rare pure-`y` names (Lynn/Brynn/Gwyn) are
   now rejected too — acceptable vs. admitting consonant-cluster garbage.
