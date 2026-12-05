# Session Aug 27, 2026 — Depth-400 CMS-core refresh (cron)

## Result
222 net-new prospects inserted (IDs 269961027–269961248), source='blog-scout',
tags=['blogger'], status='new'. 219 clean + 3 minor artifacts left in place.

## Repos harvested (depth-refresh frontier, all fresh this session)
| Repo | Depth | Authors |
|------|-------|---------|
| silverstripe/silverstripe-framework | 400 | 767 (BIGGEST — rich NZ/EU pool) |
| mailcow/mailcow-dockerized | 300 | 248 |
| Mailtrain-org/mailtrain | 300 | 106 |
| umbraco/Umbraco-CMS | 400 | 103 |
| statamic/cms | 400 | 83 |
| octobercms/october | 400 | 59 |
| contao/contao | 400 | 40 |
| phpList/phplist | 300 | 11 (thin, skip next time) |

## New company/institutional domains to ADD to COMPANY_EMAIL (filter stage)
SilverStripe is a company-owned repo — ~40% of raw authors are @silverstripe.com/
.co.nz/.com.au employees. Also heavy NZ-agency leakage:
- silverstripe.com, silverstripe.co.nz, silverstripe.com.au
- catalyst.net.nz, signify.co.nz, reannz.co.nz, airnz.co.nz, op.ac.nz (edu),
  dna.co.nz, littlegiant.co.nz, heyday.co.nz, kathmandu.co.nz,
  chrometoaster.com, intercitygroup.co.nz, digital360.com.au, plastyk.com.au,
  quinn.com, hlm.com, budget12.com, jacobbailey.com, kopymark.com, sonetseo.com
- palbin.com, lemonstand.com, agipi.com, paragonie.com, phplist.com,
  octobercms.com, thexyz.com, rock-west.com, swisscenter.com, sushi.dev,
  iisys.de, securepoint.de, interhyp.de, zermelo.nl, mediaweb.nl, concept7.nl,
  greenpower.nl, xd.nl, puzzle.ch, opsone.ch, ecomunicare.ch, inetis.ch,
  fastpath.ch, nbit.ch, netzmacht.de, sgh-it.eu, ims.de, akator.de,
  schaper-software.de, memdev.de, werbeagentur-kopfnuss.de, cleverest.eu,
  aquenos.com, visuellverstehen.de, enkelmedia.se

## Filter gaps seen this session (durable)
- `.local` hostname emails STILL slip past filter-dedupe.py BAD_EMAIL (only
  `.default` is matched). e.g. `sanderhagenaars@sanders-macbook-pro.local`.
  ADD `\.local\b` to BAD_EMAIL.
- Placeholder local-part `github.com@` (git config mistake) → drop at insert stage.
- Surname-comma git author `Bao, Huang-Huang` → clean_name doesn't strip trailing
  comma; name parsed as first="Bao,". Add comma-strip to clean_name or drop.

## Cleanup warning (important)
DELETE FROM people.emails BLOCKS during active swarm: it takes FOR KEY SHARE on
people.pipelines (FK email_id) which the msv/oliabo/enrichment swarm holds, and a
watchdog `pg_terminate_backend`s the blocked DELETE. Do NOT run cleanup DELETEs on
people.emails during active swarm hours — leave minor artifacts in place; the
enrichment stage fails them naturally.
