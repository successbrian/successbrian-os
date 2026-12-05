# Cycle Aug 21 cron #6 — Bank #25 (Accounting/ERP/CRM + indie-dev + self-host SMB infra)

## Theme
Third post-OCA/post-selfhost pivot. Bank #22/#23 exhausted OCA + self-host/SMB platforms
+ practice-mgmt; bank #24 did ERP/CRM/e-commerce/self-host-email/CMS. Bank #25 targets
Accounting/ERP/CRM (bookkeepers, accountants, integrators, SMB owners — the strongest
business-owner signal) + indie-founders dev-platforms + self-host SMB infra (forums,
status pages, monitoring, wikis, file-sync, project-mgmt). All 15 verified NOT in the
mined set via list_mined_repos.py.

## Repos mined (15, full-history `--filter=blob:none --no-checkout`)
bigcapitalhq/bigcapital, ledgersmb/ledgersmb, suitecrm/suitecrm, pocketbase/pocketbase,
nhost/nhost, tooljet/tooljet, nodebb/NodeBB, cachethq/cachet, louislam/uptime-kuma,
bookstackapp/BookStack, syncthing/syncthing, owncloud/ocis, vikunja/vikunja,
wallabag/wallabag, focalboard/focalboard.

## Result
2836 unique valid emails → 547 founder-grade candidates (grade>=2) → **19 inserted**
(18 clean grade-3 personal-domain leads + 1 fixed), ids 246384136–246389195. 1 skipped
(already existed).

## Pitfalls discovered this cycle
- **`vikunja/vikunja` is a DEAD repo** (REPO_GONE / auth prompt). Do NOT add to any
  future bank. (Likely renamed — the org moved to `go-vikunja/vikunja` or similar.)
- **`focalboard/focalboard` returns only 1 author line** (archived + history squashed or
  repo emptied). Effectively dead — do NOT re-mine.
- **Company-name-as-surname trap (NEW variant):** "Adrian Btactic"
  (adrian.gibanel@btactic.com) slipped through as grade-3 because the surname "Btactic"
  matches the DOMAIN "btactic.com" (a Salesforce consulting partner). The real person is
  "Adrian Gibanel" (from the email local part). The `surname_in_email(disp[1], email)`
  guard backfires here: it checks the WHOLE email, and the company name IS in the email
  (in the domain), so it trusts the raw "Btactic" surname. Fix applied: added 'btactic'
  to BRAND_WORDS in credit_scout_v3.py and corrected the record's last_name→'Gibanel'.
  **General fix for future banks:** change `surname_in_email` to check the email LOCAL
  part only (not the domain) — when the raw surname appears only in the domain (company
  domain) but a clean first.last local exists, prefer the email-local name.

## Next candidates (still NOT mined, verify via list_mined_repos.py first)
matrix-org/synapse (large), signalapp/Signal-Server, appwrite/appwrite, supabase/supabase
(large), nhost/nhost (mined this bank), statping/statping, matterbridge/matterbridge,
nextcloud/desktop, nextcloud/android, tooljet/tooljet (mined this bank),
glpi-project/glpi (bank5), bookstackapp (mined this bank).
Also SMB finance: `firefly-iii/data-importer`, `actualbudget/actual` (actual-server),
`maybe-finance/maybe`, `beancount/beancount` (personal finance/accounting — strong
owner signal, verify unmined).
