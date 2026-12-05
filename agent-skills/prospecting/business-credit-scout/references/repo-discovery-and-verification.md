# Repo Discovery & Pre-Clone Verification (building a new bank)

How to assemble a fresh `BANK = [...]` list for a GitHub repo-mining cycle.
Consolidated from bank #15 (Aug 19) and bank #30 (Aug 24) — the two sessions that
discovered fresh repos at scale. Read this before hand-curating a new bank.

## The reliable 3-step path

1. **Name established open-source business projects from known verticals** — church
   management, VoIP/telecom, event ticketing, hospital/EHR, recruiting/ATS, CRM,
   legal, field-service, etc. Hand-recalling real, established projects beats the
   search API every time.

2. **Verify existence + estimate community size with `git ls-remote`** — far faster
   than a full clone and doubles as a community-size proxy:
   ```bash
   git ls-remote https://github.com/OWNER/REPO.git | wc -l
   ```
   - `>1000 refs` → large established community (fine; business-owner verticals
     usually stay clean, but watch the junk-flood risk on dev-heavy repos).
   - `100–1000 refs` → sweet spot (established community, hundreds of authors).
   - `<~100 refs` → likely thin. A single-maintainer repo still shows tens of refs
     (branches + tags), so a bare count understates the gap: `emreeren/SambaPOS-3`
     (55 refs) was single-maintainer and skipped, while `nadineproject/nadine`
     (92 refs, a niche-but-real coworking community) was kept. Judge `<100` case
     by case — skip pet projects, keep niche community repos.
   - `0 refs` → repo is GONE / renamed / wrong owner (or not on GitHub at all).
     Find the correct owner; do NOT bank the wrong form.
   - Output containing `could not read Username` → repo is DEAD / renamed / private
     (same "auth prompt, not a 404" signal as a full clone). Do NOT bank it.

3. **Dedup against all prior banks**: `python3 list_mined_repos.py OWNER/REPO ...`
   — every candidate must come back `NEW`.

## Why the GitHub search API is NOT primary discovery

Unauthenticated `search/repositories` is heavily polluted with college capstones,
privacy-policy pages, and SEO spam. Use it only to jog memory for a niche; always
gate any hit through the `git ls-remote` ref-count check and `list_mined_repos.py`.

## Keyword-ambiguity hijack (bank #32, Aug 24)

Some business-owner niche keywords are hijacked by an UNRELATED dominant meaning
on GitHub — the search returns zero relevant repos regardless of star sort. This
is distinct from the college-capstone pollution: the results aren't low-quality
business projects, they're a *different category entirely*. Proven collisions:

- `self storage` → self-hosted file storage (cloudreve, OxiCloud, flatnotes,
  droppy, hoodik) — NOT self-storage-facility software.
- `funeral home` → Bee Movie quote-spam repos (`Comp_Sci_Sem_2`,
  `MarkipTheMudkip/in-class-project-2`, `S4ltster/Beemovie`) — the phrase
  "funeral home" appears inside a viral quote, flooding search.
- `pest control` → the Pest PHP testing framework (`spatie/pest-plugin-*`) and a
  `js13kgames` entry "Pest Control: Weasels" — NOT pest-control businesses.
- `hvac service` → HVAC IoT/MQTT automation (`echonetlite-hvac-mqtt-service`,
  Renault Zoe charge-shifting) — NOT HVAC field-service businesses.
- `chiropractic practice`, `landscaping business`, `trucking dispatch`,
  `construction estimating` → college capstones and single-maintainer pet repos
  (0–50 stars), the usual capstone pollution.

When a keyword returns a wall of irrelevant/off-topic repos, STOP searching and
hand-recall established projects in that vertical instead — `git ls-remote` +
`list_mined_repos.py` will then confirm which are fresh. Do not keep re-phrasing
the same poisoned keyword.

## Org-name ambiguity (not casing — the org itself is wrong)

`git ls-remote --heads` can return a *single stub ref* (1 line) for a repo that
looks right by URL but is a redirect, archived shadow, or simply the **wrong org**.
A major active project will have many branch refs (dozens to thousands); **1 ref
is a red flag for an org-name ambiguity** — probe alternate orgs before banking.

Concrete cases (discovered Aug 27, bank #48):
| Wrong org/repo (CLONE_FAIL: REPO_GONE) | Correct org/repo | Refs |
|---|---|---|
| `medusa/medusa` | `medusajs/medusa` | 2127 |
| `solidus/solidus` | `soliduspay/solidus`? (1 ref — likely stub, skip) | 1 |
| `yetiforce/yetiforce` | `yiforum/yetiforce`? (1 ref — likely stub, skip) | 1 |
| `barassist/barassistant` | (no alt found in common orgs — skip) | 1 |
| `floreant/floreant-pos` | `floreant-pos/floreant`? (1 ref — archived?) | 1 |

**Triage rule:** if the only correct org still yields ≤~5 refs, the project has
likely migrated off GitHub or is a pet fork — do NOT bank. Cross-reference with
the project's official docs/site to find the current canonical repo URL.

## `list_mined_repos.py` blind spot

`list_mined_repos.py` globs only `credit_scout_github_bank*.py`. Scripts named
differently (e.g. `credit_scout_github_fresh_bizcredit.py` — bank #47) are **NOT**
tracked, so their repos silently appear as `NEW`. Workaround: always run
`python3 list_mined_repos.py owner/repo` against the *full* bank list before
building a new bank, and/or rename non-conforming scripts.

## Pitfalls

- **Verify `owner/repo` casing exactly.** Well-known projects move orgs, rename,
  or aren't on GitHub at all. Known dead/wrong forms (Aug 24, banks #30 + #31):
  - `SparkDevelopmentNetwork/Rock` → correct is `SparkDevNetwork/Rock` ("Dev", not "Development")
  - `evergreen-ils/Evergreen` → correct is `evergreen-library-system/Evergreen` (org renamed)
  - `jlawyer-org/jlawyer`, `opensis/OpenSIS`, `orangescrum/orangescrum`, `tecnoteca/cmdbuild` → dead on GitHub
  - `gnuhealth/gnuhealth` → GNU Health hosts on Codeberg, not GitHub
  - `frontaccounting/frontaccounting` → SourceForge-only, not on GitHub
  - `vanilla/vanilla` → Vanilla Forums went proprietary (repo gone)
  - `openbravo/openbravo` → 3 refs = stub/redirect, not the real codebase
  - `nopcommerce/nopcommerce` → correct is `nopSolutions/nopCommerce` (lowercase org wrong)
  - `vtiger/vtiger` → 0 refs (vtiger CRM no longer hosts on GitHub)
  - `ofbiz/apache-ofbiz` → 0 refs (Apache OFBiz moved off GitHub)
  All return `0 refs` (or a thin stub) via `git ls-remote` — never bank them.
- **`list_mined_repos.py` self-reference.** It globs EVERY `credit_scout_github_bank*.py`,
  including the new bank script once you write it. So run the candidate dedup check
  BEFORE creating the new bank file — after the file exists, its own `BANK` list
  self-reports as "mined". Same gotcha when writing an ad-hoc verification that
  asserts "no repo mined by a prior bank": exclude the current bank's own file from
  `mined_repos()` first (filter out entries whose bank tag is the current bank).
