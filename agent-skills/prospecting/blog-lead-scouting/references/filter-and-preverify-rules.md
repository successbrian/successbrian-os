# Blog Scout — Durable Filter & Pre-verify Rules

Consolidated rules that apply EVERY session. Canonical filter implementation is
`scripts/filter-dedupe.py`; keep this file and that script in sync.

## Hostname / machine emails — NOT personal, always drop
Device/hostname addresses, not real people:
- `.localdomain` — e.g. `dcuomo56@DESKTOP-CEV4SBD.localdomain` (batch7)
- `.local`, `.home`, `.lan` — mDNS/AVAHI suffixes
- `.default` — macOS git hostname, e.g. `andrewsaint@Andrews-iMac.default` (Aug 24)
- `-mbp.` / `macbook` — e.g. `Vishwaeshs-MBP.home`, `Tianshus-MBP.MG8702`
- `attlocal` (AT&T residential gateway), `cable.` — e.g. `Trentons-MBP.cable.rcn.com`
- `mynetworksettings.com`
- `(none)` — local machine hostnames that leak through in some repos (Nikola, Aug 26)

Add new hostname suffixes to `filter-dedupe.py` BAD_EMAIL regex as they surface.

**Round 8 sync-gap fix (Sep 1):** these hostname suffixes had been added to
`blog_scout_topic_search_v3.py` (search pipeline) but NOT to `filter-dedupe.py`
(3-stage clone pipeline) — so `.local`/`.home`/`.lan`/`.localdomain`/`attlocal`/
`.cable.` emails leaked through the clone path (e.g. `arasuvel@D005.local`,
`brad@Brads-MacBook-Pro.local`). Both filters now carry the full hostname set.
**Rule: this repo has THREE filter/insert surfaces** — `filter-dedupe.py`
(BAD_EMAIL + is_bad_name), `blog_scout_topic_search_v3.py` (BAD_EMAIL_SUBSTRINGS +
NON_PERSON_SUFFIXES), and `insert-netnew.py` (role-local-part drops). When you add
a domain/suffix/rule, update ALL of them and probe a concrete email/name.

## Name rules (durable)
- Reject `"a.k.a"` / `"aka"` anywhere in the name (e.g. `Akhil a.k.a Enforcer007`).
- Reject single-letter initials as a standalone word (e.g. `A. Oguzhan Ozdemir` →
  first name `A.`). Match `^[A-Za-z]\.?$` per word.
- DO NOT reject two-letter nicknames (`BJ Burns`, `AJ`, `TJ`): they're legitimate,
  and the email local-part (`burnsbj23@gmail.com`) usually confirms the person is
  real. The single-letter check is correct; do not widen it to 2-letter words or
  you'll drop real people.

## Intra-batch same-email duplicates (nickname vs full name) — NOT caught by filter-dedupe.py
`filter-dedupe.py` dedupes each candidate against the DB via `name_dupe` (first+last match)
and `email_dupe` (email match) SEPARATELY. Two candidates in the SAME batch that share one
email but differ in name (e.g. `Ben Pryke` vs `Benjamin Pryke`, both `ninjakannon@hotmail.com`)
BOTH come back net-new — neither name nor email is yet in the DB when the per-candidate query
runs. Git author lists are full of nickname/full-name pairs (`Ben`/`Benjamin`, `Matt`/`Matthew`,
`Tom`/`Thomas`, `Vik`/`Vikram`). Round 11 hit this: `Ben Pryke` + `Benjamin Pryke` both net-new
on the same email (resolved by adding `Ben Pryke` to `insert-netnew.py` `drop_names`).

**Fix:** before inserting, group the net-new candidates by lowercased email and keep exactly
one per email (prefer the longer/full-name variant), OR add the short variant to
`insert-netnew.py` `drop_names`. There is NO automated intra-batch email dedup today — a
hand-review of the net-new list grouped by email is the current backstop.

## `insert-netnew.py` — `created_date` must be set explicitly
`people.people.created_date` has NO DB default. The INSERT in `insert-netnew.py`
was missing it → all rows landed with NULL `created_date` (breaks time-based
dedup/queries). FIXED (INSERT now sets `created_date = now()`). This is the SAME
bug that hit `blog_scout_personal_blogs.py` earlier — every insert path in this
pipeline must explicitly set `created_date = now()`. The in-script `primary_email`
backfill (`UPDATE ... FROM people.emails`) is ALSO still unreliable — it reports a
rowcount but leaves `primary_email=NULL`; run that backfill as a SEPARATE psql
command after insert.

## Company/institutional domains added Aug 27 #2 (depth-800/fresh-core harvest)
New domains from neos/craftcms/typo3/wagtail/zola/processwire/11ty repos, added to
`filter-dedupe.py` COMPANY_EMAIL: neos.io, sandstorm.de, sandstorm-media.de,
sitegeist.de, flownative.com, mindscreen.de, netlogix.de, zwei14.de, techniconcept.ch,
kapelan.com, punkt.de, yeebase.com, isinett.de, netresearch.de, dfau.de, d-s-b.jp,
weissheiten.at, ongoing.ch, bluem.net, craftcms.com, pixelandtonic.com, codemonauts.com,
dantona.be, glue.be, funko.com, connectical.com, developion.com, emico.nl, dolphiq.nl,
lfamachines.com, reelworx.at, tibe.no, 3by5.no, punchbuggy.com.au, union.co, neplanet.com,
servusalps.com, vividvisions.com, syncoda.nl, typo3.org, typo3.com, wazum.com, ambranet.de,
devsk.io, microstrategy.com, lookback.io, derivco.co.za, grrr.nl, tui.de, silexlabs.org,
lundgrenlindqvist.se, nitsan.ai, rostock-ahoi.de.

**Subdomain gotcha recurred (mocsystems.dk etc.):** a company domain reached via a
subdomain (`anders@dyson.mocsystems.dk`, `j0r9xy@tx940101.open.etat-de-vaud.ch`,
`himanshu.ramavat@mail.nitsan.ai`, `leo.schaefer@stud.uni-goettingen.de`) does NOT match
the `@domain\.com`-anchored COMPANY_EMAIL. These slip past the automated filter and must
be caught at hand-review. In the curated insert stage, check `email_domain()` against the
DROP_DOMAINS set by *suffix* (endswith) as well as exact match, or eyeball subdomain +
junk-local-part rows (`j0r9xy@`, numeric/random local-parts) before insert.

## Repo-name pre-verification (before cloning)
Wrong/renamed orgs fail `git clone` with "could not read Username" — identical to
auth-gated repos. Pre-verify EVERY repo before wiring it into clone-extract.py:
```
git ls-remote https://github.com/<org>/<repo>.git
```
OK = reachable. FAIL = wrong org / renamed / auth-gated → skip.

Known org corrections:
| Topic | Wrong | Correct |
|-------|-------|---------|
| Astro cactus theme | chimame/astro-theme-cactus | chrismwilliams/astro-theme-cactus |
| LoveIt Hugo theme | dovechen/loveit | dillonzq/LoveIt |
| Mezzanine CMS | mezzanine/mezzanine | stephenmcd/mezzanine |
| All-in-one SEO | aioseo/all-in-one-seo-pack | awesomemotive/all-in-one-seo-pack |
| Keila newsletter | keila-io/keila | pentacent/keila |
| Keystatic CMS | keystatic/keystatic | Thinkmill/keystatic |
| Sveltia CMS | sveltia-cms/sveltia-cms | sveltia/sveltia-cms |

## No-reachable-repo (skip)
- hexo-theme-async — no repo at xaoxuu/ or Malania/ (ls-remote FAIL, batch7)

## Company / institutional emails (drop at hand-review)
Splunk (@splunk.com), HazelOps (@hazelops.com), Factor10 (@factor10.com), Senacor
(@senacor.com), DFKI (@dfki.de), .ac.uk, TU Munich, @redhat.com, @users.sourceforge.net,
@anonaddy.me, @automattic.com, @rtcamp.com, @alleyinteractive.com, @spryker.com,
@wiredot.com, @foxnet.fi. Add new ones to `filter-dedupe.py` COMPANY_EMAIL for recurring domains.

**Gotcha — match the EXACT domain including subdomain.** `@sourceforge\.net` does NOT
match `user@users.sourceforge.net` (the real domain carries the `users.` subdomain). When
adding a company domain, copy it verbatim from the list above (e.g. `@users\.sourceforge\.net`),
and probe a real test email through `re.compile(...).search()` before committing the regex.
A domain written too loosely silently lets company emails through; the fix is caught only by
a verify step that asserts match/no-match on concrete emails.

## Patching filter-dedupe.py — backslash-doubling trap

When adding a domain to `filter-dedupe.py` COMPANY_EMAIL / BAD_EMAIL with the `patch`
tool, the raw-string regex line is prone to the tool writing **doubled backslashes**
(`\\.` → `\\\\.` on disk). This silently changes the regex from "literal dot" to
"literal backslash + dot", so the new domain stops matching. Hit twice in one session
(Aug 24); caught only by the verify probe.

**Rule:** after ANY patch edit to the regex block, verify with a real match/no-match
probe BEFORE trusting it, and confirm the on-disk bytes show single backslashes:

```python
import re
src = open('.../scripts/filter-dedupe.py').read()
# targeted extraction — avoids running the module's main body (which regenerates net_new.json)
m = re.search(r'^COMPANY_EMAIL\s*=\s*re\.compile\((.*?)\)\s*$', src, re.S | re.M)
rx = eval('re.compile(' + m.group(1) + ')')
rx.search('chris.runnells@automattic.com')   # expect truthy
```

Read the file back with `read_file` — the regex constants should show `\\.` (single
backslash), NOT `\\\\.`. Running `exec(compile(src,...))` works but also re-runs the
module body (regenerates `/tmp/blogscout/net_new.json`), so prefer the targeted
`re.search(...)` extraction above.

## Placeholder / junk email local-parts (drop at hand-review)
A git author email with a valid TLD (gmail etc.) can still be a throwaway — the local-part
is the tell. Drop when the local-part is clearly not a person's name: `authfailed@gmail.com`
(batch9), plus `test@`, `example@`, `foo@`, `bar@`, `nobody@`, `placeholder@`, `user@`.
These pass the BAD_EMAIL/COMPANY_EMAIL regexes (valid domain) so they must be caught in the
insert-stage `drop_names`/`drop_emails` curation, not the filter stage.
