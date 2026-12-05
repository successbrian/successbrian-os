# Cycle — Aug 22, 2026 — Bank #27

**Method:** GitHub repo mining, fresh bank #27 (vertical-SaaS / SMB operator pivot).
Repos surfaced via GitHub `search/repositories` across under-mined verticals — farm
mgmt, delivery, real-estate CRM, hospital/health-facility, invoicing, appointment
scheduling, yoga/fitness studio, legal practice, membership, fleet, coworking — then
deduped against the mined set via `list_mined_repos.py` (all 20 verified NEW before
cloning; 0 CLONE_FAIL).

**Bank:** `credit_scout_github_bank27.py` — 20 repos.

| Repo | Author lines | Theme |
|------|-------------|-------|
| hmislk/hmis | 53242 | hospital info mgmt (LK) |
| ekylibre/ekylibre | 23573 | farm FMIS (FR) |
| faveosuite/faveo-invoicing-community | 8150 | SaaS billing |
| costasiella/costasiella | 5881 | yoga studio |
| openstudioproject/openstudio | 3993 | yoga studio |
| clubmaster/clubmaster | 3735 | membership (Symfony) |
| Tymeslot/tymeslot | 3316 | scheduling (Elixir) |
| enatega/food-delivery-multivendor | 2917 | delivery |
| AnikaLegal/clerk | 2390 | legal case mgmt |
| prolinkinfo/RealEstateCRM | 1845 | real-estate CRM |
| poowf/invoiceneko | 492 | invoicing |
| ndianabasi/akpoho-invoicing-software | 365 | invoicing |
| vhodges/dovetail | 315 | coworking membership |
| lawflow-boop/LawLink | 244 | law practice |
| usetania/tania | 192 | farm mgmt (Go) |
| 4csolutions/casecentral | 111 | legal practice |
| HashenUdara/edoc-doctor-appointment-system | 60 | appointments |
| jmnda-dev/fleetms | 58 | fleet maintenance |
| heshanera/HealthPlus | 31 | health facility |
| derekallard/BambooInvoice | 2 | invoicing (abandoned) |

**Yield:** 244 unique valid emails → 42 founder-grade (grade≥2) → **11 inserted**
(5 grade-3 personal-domain, 6 grade-2 first.last free-mail), 1 skipped (already in DB).
Post-insert cleanup: 1 rejected + 2 surname corrections (net 10 clean leads).

**Final clean leads (ids 250729613–250729623):**
- Jérôme Tamarelle — jerome@tamarelle.net (grade 3)
- Jason Hsu — jhsu802701@jasonhsu.com (3)
- Mateo Greil — mat@greil.fr (3)
- Rémi Piotaix — remi@piotaix.fr (3)
- Wilco Hofman — wilco@baanhofman.nl (3)
- Alexandre Lecuelle — alexandre.lecuelle@gmail.com (2)
- Buddhika Ariyaratne — buddhika.ari@gmail.com (2) [corrected from "Ari"]
- Cyril Rohr — cyril.rohr@gmail.com (2)
- Emma Dorie — emma.dorie@gmail.com (2)
- Fariz Syahputra — fariz.yoga@gmail.com (2) [corrected from "Yoga"]

**Rejected:** Denish Prolink (denish.prolink@gmail.com, id=250729621) — company-name
-as-surname; "prolink" = prolinkinfo/RealEstateCRM company, git author name was the
handle "Denish-prolink" with no real surname.

**Pitfalls discovered / fixes landed:**

**Post-insert verification — mandatory every bank run.** The founder-grade gate
(grade≥2) still admits false positives that only surface by grepping the
freshly-cloned repos for the inserted emails' raw author lines:

```bash
git -C <clone> log --all --format='%an <%ae>' | grep -i <email>
```

Then reconcile the surname against the display name. Three recurring classes, all
caught + corrected/rejected post-insert this cycle: (1) **company-name-as-surname** —
`denish.prolink@gmail.com` → "Denish Prolink" where "prolink" = repo ORG
(prolinkinfo/RealEstateCRM); git author was the handle "Denish-prolink" → add org
token to BRAND_WORDS + `SET status='rejected'`; (2) **abbreviated email-local
truncating surname** — `buddhika.ari@gmail.com` → "Buddhika Ari", display name
"Dr. M H B Ariyaratne" → `SET last_name='Ariyaratne'`; (3) **3-part names, middle
name mistaken for surname** — `fariz.yoga@gmail.com` → "Fariz Yoga", display name
"Fariz Yoga Syahputra" → `SET last_name='Syahputra'`. Corrections are `UPDATE
people.people SET last_name=... WHERE id=...`; rejects are `SET status='rejected'`
(never DELETE — avoids enrichment-daemon lock contention).

- `prolink` added to BRAND_WORDS in `credit_scout_v3.py` (company-name-as-surname via
  free-mail alias — `firstname.company@gmail.com`).
- **Initial-bearing git names** — `Dr. M H B Ariyaratne <buddhika.ari@gmail.com>`: the
  abbreviated email local (`buddhika.ari`) truncates the surname to "Ari"; the full
  surname "Ariyaratne" lives in the git display name. Not auto-fixable — manual
  correction from `git log` display name. Watch for `Dr.`/`Eng`/`Mr.` prefixed git
  names + abbreviated `first.xxx@gmail.com` locals.
- **3-part Indonesian/Javanese names** — `Fariz Yoga Syahputra <fariz.yoga@gmail.com>`:
  `name_from_email_local` picks local parts[0]+[-1] = "Fariz"+"Yoga", but "Yoga" is a
  middle name and "Syahputra" (absent from email) is the real surname. Manual
  correction from git display name. Ambiguous, not auto-fixable.

**Next candidates (verify via list_mined_repos.py before use):**
pharmacy-management repos surfaced but skipped this cycle as college-final-year
projects (thin yield): `LalanaChami/Pharmacy-Mangment-System` (659★),
`syedibrahim/Pharmacy-Management-System` (349★),
`MusheAbdulHakim/Pharmacy-management-system` (189★). Also unmined: `clawnify/open-salon`
(27★, same org as already-mined open-fieldservice/open-dentist),
`vfixtechnology/appointment-booking-system` (68★), `pydevcasts/insurance` (16★),
`hajdu-patrik/ARSM` (14★ auto-repair).
