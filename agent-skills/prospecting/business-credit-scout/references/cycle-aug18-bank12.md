# Aug 18, 2026 — Cron Session — GitHub Bank #12

## Summary
- **270 leads inserted** (263 net new after 7 junk marked `rejected`) from bank #12
  (personal/small-biz finance / real-estate-rental / workflow-automation / survey /
  helpdesk-MSP / forum-community / SMB-ERP-forks / ecommerce / email-marketing /
  net-infra / e-portfolio / CMS repos).
- **20 of 24 repos cloned OK**; 4 gone/renamed (auth-prompt "could not read Username"):
  `MaximeCaron/homebank`, `OpenEstate/OpenEstate-ImmoTool`, `solidres/solidres`,
  `xtuple/xtuple` — retire these from future banks.
- **525 unique valid emails** harvested; 270 inserted, 255 skipped (bot/role/junk/duplicate).
- DB total credit-scout: 3936 → 4206 (id range 238014220–238015686).

## Bank #12 repos (24, 20 cloned OK)
Personal/small-biz finance: `moneymanagerex/moneymanagerex` (506 lines),
`KDE/kmymoney` (120), `MaximeCaron/homebank` (GONE).
Real estate/rental: `OpenEstate/OpenEstate-ImmoTool` (GONE), `jomres/Jomres`,
`solidres/solidres` (GONE).
Workflow automation: `n8n-io/n8n` (120), `activepieces/activepieces` (120),
`windmill-labs/windmill` (120).
Survey: `LimeSurvey/LimeSurvey` (120).
Helpdesk/MSP: `ladybirdweb/faveo-helpdesk` (271), `uvdesk/community-skeleton` (364).
Forum/community: `flarum/flarum` (141), `nodebb/nodebb` (261).
SMB ERP forks: `flectra-hq/flectra` (150), `xtuple/xtuple` (GONE).
Ecommerce: `EC-CUBE/ec-cube` (5504) — dominant.
Email marketing: `acyba/acymailing` (157).
Net infra: `netbox-community/netbox` (196).
E-portfolio/LMS: `MaharaProject/mahara` (1996).
CMS: `wagtail/wagtail` (120), `TYPO3/typo3` (120), `getgrav/grav` (1092),
`concretecms/concretecms` (12817) — largest.

## Yield by source (top contributors)
- **EC-CUBE/ec-cube** (5504) — Japanese SMB ecommerce agencies/devs
  (ec-cube.co.jp, yrglm.co.jp, capsor.co.jp, cajiya.co.jp, re-fine.jp).
- **concretecms/concretecms** (12817) — agencies/freelancers (concretecms.com,
  concrete5.co.jp, openeducat.com/techreceptives.com — Indian edtech, openeducat).
- **getgrav/grav** (1092) — freelancers/agencies.
- **MaharaProject/mahara** (1996) — coaches/trainers/e-learning.
- **moneymanagerex** (506) — small-biz finance owners/bookkeepers.
- **uvdesk + faveo-helpdesk** — MSP/helpdesk providers (Middle East + India heavy).

## Founder/owner-grade leads surfaced
- `Toby Zerner` (Flarum founder, toby.zerner@gmail.com)
- `Julian Lam` (NodeBB founder, julian@nodebb.org)
- `Mo Abuaboud` (Faveo Helpdesk founder, moabuaboud@gmail.com)
- `Kentaro Ohkouchi` (EC-CUBE lead, nanasess@fsm.ne.jp)
- `Gaurav Patel` / `Rohit Prajapati` / `Priyal Panchal` / `Shreyas Chaudhari`
  (OpenEduCat / TechReceptives — Indian edtech team)
- `Evan Cooper` (Concrete CMS, evan@concretecms.com)

## Junk caught post-insert (7 marked `rejected`)
- `Daemon Script` (scripty@kde.org) — KDE scripty bot; fake git-author name.
- `Thought Designs` (thoughtspacewebsites@gmail.com) — company name.
- `George Ef` (george.a.ef@gmail.com) — 2-char truncation surname.
- `Pyon Ppppp` (pyon.ppppp@gmail.com) — consonant-cluster garbage surname.
- `Qwert Izayoi` (qwert.izayoi@gmail.com) — "Qwert" keyboard junk first name.
- `Tky Saitama` (tky.saitama@gmail.com) — "Tky" consonant-only first name.
- `Ben Faker` (faker@ben-ali.tn) — "Faker" junk surname.

## Changes applied
1. **Bank #12 script adds `BARE_EMAIL_LOCAL`** — rejects emails whose local part
   (before `+`) is a bare role word (`ci`/`cd`/`ops`/`dev`/`build`/`deploy`/...).
   Fixes bank #11's `ci@photoprism.app` → "Cathie Integra" leak.
2. **v3 `JUNK_WORDS` extended**: `daemon`, `script`, `scripty`, `designs`,
   `faker`, `qwert`, `thought`, `tky`.
3. **`jomres/Jomres`** cloned OK this cycle (was listed as a fresh candidate; keep
   it in rotation — vacation-rental/property owners).

## New pitfalls / notes
1. **`REPO_GONE (auth prompt)` = repo renamed/made-private** — not a network
   failure. Retire `homebank`, `OpenEstate-ImmoTool`, `solidres`, `xtuple`.
2. **`git log --depth 120` caps huge repos** (n8n, TYPO3, wagtail, windmill,
   activepieces, LimeSurvey, kmymoney all returned exactly 120 author lines =
   depth-limited). These big repos' recent committers are mostly already in DB
   from earlier banks (email-dedup), so yield is thin. Prefer mid-size niche
   repos over top-100 mega-repos for NEW leads.
3. **Consonant-only FIRST-name leak remains** — `Tky` (3 chars, no aeiou) passed
   because the consonant-only gate only checks surnames. Consider a first-name
   vowel gate (`any(c in 'aeiou' for c in first)`) for 3+ char first names in a
   future bank.
4. **KDE/automation bots use plausible git-author names** (`Daemon Script` <
   scripty@kde.org>). The `BARE_EMAIL_LOCAL` check won't catch `scripty@`; add
   `scripty` to JUNK_WORDS (done) but also watch for other automation-account
   local parts (`scripty`, `nightly`, `jenkins`, `buildbot`, `l10n`).
