# Aug 17, 2026 — Cron Session — GitHub Bank #11

## Summary
- **231 leads inserted** (223 net new after 8 junk marked rejected) from bank #11 (doc-mgmt / team-wiki / note-PKM / PM / no-code / event-ticketing / delivery-coop / healthcare / insurance / fitness / marketing / photography repos).
- All **21 repos cloned OK** (0 gone/renamed this cycle).
- **603 unique valid emails** harvested; 231 inserted, 372 skipped (bot/role/junk/duplicate).
- DB total credit-scout: 3705 → 3936 (this run's id range 237841532–237842270).

## Bank #11 repos (21, all cloned OK)
Doc mgmt: `paperless-ngx/paperless-ngx`.
Team wiki/knowledge: `outline/outline`, `dokuwiki/dokuwiki`, `xwiki/xwiki-platform`.
Note/PKM: `logseq/logseq`, `laurent22/joplin`, `siyuan-note/siyuan`, `AppFlowy-IO/AppFlowy`, `toeverything/AFFiNE`.
PM: `makeplane/plane`, `mattermost/focalboard`, `hcengineering/platform`.
No-code: `nocobase/nocobase`.
Event ticketing: `pretix/pretix`, `attendize/attendize`.
Delivery co-op: `CoopCycle/coopcycle`.
Healthcare: `frappe/health`.
Insurance: `openimis/openimis-be_py`.
Fitness/gym: `wger-project/wger`.
Marketing: `shlinkio/shlink`.
Photography: `photoprism/photoprism`.

## Yield by source (top contributors)
- **dokuwiki/dokuwiki** (3103 author lines) — dominant. Long tail of independent consultants/self-hosters (cosmocode.de, splitbrain.org, jalakai.co.uk, maxtruxa.com, satware.com, lunetics.com).
- **shlinkio/shlink** (2306) — marketing agencies/consultants (ramy.io, deucecreative.co.uk, weblyan.se).
- **wger-project/wger** (967) — gym/fitness SMB.
- **attendize/attendize** (819) — event organizers (vitisevents.com, attendize.com founder Dave Earley).
- **mattermost/focalboard** (552) — mattermost.com employees + independent devs.

## Quality notes
- Founder/owner-grade leads surfaced: `Michael Mayer` (PhotoPrism founder, michael@photoprism.app), `Dave Earley` (Attendize founder, dave@attendize.com), `Andreas Gohr` (DokuWiki founder, andi@splitbrain.org), `Alejandro Celaya` (Shlink founder).
- 8 junk records marked `rejected` post-insert (pseudonyms + bot/role emails that slipped the filters):
  - `Merefox Retronica` (merefox@naver.com) — pseudonym, "Retronica" not a surname.
  - `Jpdroid Jpo` (jpdroid.jpo@gmail.com) — "Jpdroid" junk first name.
  - `Wes From` (stararmy@gmail.com) — "From" word-as-surname.
  - `Stooner Hoe` (stooner.hoe@gmail.com) — "Stooner" junk first name.
  - `Cristian Deluxe` (djcristiandeluxe@gmail.com) — "Deluxe" junk surname.
  - `Ninguém Mesmo` (weblate@rasparta.org) — Portuguese "Nobody Really" + weblate role email.
  - `Floris Contactmail` (floris.contactmail@gmail.com) — "Contactmail" role-word surname.
  - `Cathie Integra` (ci@photoprism.app) — `ci@` CI-bot email with a fake git-author name.

## New pitfalls / notes
1. **`ci@domain` CI-bot slips via the git-author NAME, not the email local.** `ci@photoprism.app` → `name_from_email_local` correctly returns `None` (2-char local), but the fallback `split_name("Cathie Integra")` accepts the plausible-looking fake git-author name, so the bot row gets inserted with name "Cathie Integra". **Fix for future banks: reject any email whose local part (before `+`) is a bare role word (`ci`, `cd`, `ops`, `dev`, `build`, `deploy`) regardless of git-author name — add to a bare-role-email-local check in `valid_email` or the bank script's `is_bot_email`.**
2. **Pseudonym git-author names still slip name filters.** "Merefox Retronica", "Ninguém Mesmo" ("Nobody Really"), "Cristian Deluxe" — none of the component words are in BRAND_WORDS/JUNK_WORDS/PSEUDONYM. Adding `deluxe`, `retronica`, `stooner`, `jpdroid`, `mesmo` to JUNK_WORDS would catch these, but it's whack-a-mole. The cleanest signal is: **if the git-author name word-for-word produces a surname that is also a common English noun/adjective not in COMMON_FIRST/known-surnames, flag for manual review.** Leave the cheap word-list additions; accept ~3% pseudonym leakage per bank (downstream MSV/holehe refines).
3. **Duplicate-person rows from multi-email committers (recurring, acceptable).** Andreas Gohr, Michael Hamann, Mikael Mattsson, Etienne Marais, Sam Bell, Jeremy Quinton, Patrick Delcroix, Damian Borowiecki, Alejandro Celaya each appear 2× with distinct emails. Email-dedup (not name-dedup) means each email → its own person row. Acceptable for a scouting pipeline; downstream dedup by name/holehe can merge.
