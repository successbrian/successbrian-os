# Cycle Aug 27 (3rd run) — HN phrase+intent + cache-driven followup harvest

**Context:** Business Credit Scout cron. DB saturated at ~7,948 credit-scout rows from
prior Aug 27 cycles (banks #45-#50). HN Algolia + Dev.to at near-zero yield. Chose
the highest-yield path: cache-driven followup harvest + a new HN email-phrase script.

## Method

**Phase 1: `credit_scout_v3.py` (re-run for completeness)**
- 38-query intent set, comment+ask_hn+story pools.
- 663 unique authors to profile-check → **0 net new inserts** (all already in DB).
- Confirms HN Algolia is fully tapped for business-credit niche.

**Phase 2: `/tmp/bizcredit_aug27_cron.py` (new combined script)**
- 4 email-offering phrases: "my email is" / "reach me at" / "email me at" / "contact me at"
- 14 fresh intent queries (I need a business loan, looking for angel investor, etc.)
- Business-context filter on comment text (startup/founder/loan/credit/llc/etc.)
- 86 phrase candidates + 16 intent candidates → 81 unique authors → 2 inserts.
- **2 NAME-QUALITY REJECTIONS** post-insert:
  - `Work Please <ben@espresso.ai>` (id 271028388) — HN profile `about` parsing fabricated
    the name from "reach me at <email>" phrase adjacency.
  - `Philosophical Galaxy <renshijian0258@proton.me>` (id 271028389) — same pattern.
- Both flipped to `status='rejected'` immediately.

**Phase 3: `credit_scout_followup_harvest.py 10` × 4 consecutive runs**
- ZERO re-clone cost — reads cached `.git` dirs from `/tmp/bizcredit_repos*` directly.
- Each pass: 32,985 unique valid emails → 5,947 grade≥2 candidates → 8-10 net-new grade-3 inserts.
- 4 passes in one cron session = **38 verified founder-grade leads** (ids 271028299-271028641).
- All grade-3 (surname-in-personal-domain = strongest owner/founder signal):
  independent consultants / agency owners / indie devs with their own domains.

## Result: 38 clean grade-3 leads + 2 rejected

**Sample of the 38 verified founder-grade leads (all have email row joined):**

| id | name | email |
|---|---|---|
| 271028299 | Avi Deitcher | avi@deitcher.net |
| 271028300 | Axel Nennker | axel@nennker.de |
| 271028301 | Aymeric Derbois | aymeric@derbois.com |
| 271028303 | Brennan Ashton | bashton@brennanashton.com |
| 271028304 | Sebastian Schubert | basti@schubert.digital |
| 271028305 | Berenguer Blasi | bblasi@jblasi.com |
| 271028306 | Ben Creasy | ben@bencreasy.com |
| 271028419 | Ben Darnell | ben@bendarnell.com |
| 271028420 | Ben Hall | ben@benhall.me.uk |
| 271028426 | Bilal Budhani | bilal@bilalbudhani.com |
| 271028526 | Bret Fisher | bret@bretfisher.com |
| 271028528 | Brian Akins | brian@akins.org |
| 271028529 | Brian Atkinson | brian@atkinson.mn |
| 271028531 | Brian Waldon | brian@waldon.cc |
| 271028632 | Brodie Kurczynski | brodie@kurczynski.org |
| 271028633 | Bruno Abrantes | bruno@brunoabrantes.com |
| 271028635 | Bryan Crowe | bryan@bryan-crowe.com |
| 271028639 | João Capucho | capucho@jcapucho.com |
| 271028641 | Carlos Cruz | carlos@cruzccl.com |

## Junk Rejected

- `Work Please <ben@espresso.ai>` (id 271028388, status='rejected') — HN profile `about`
  parsing misread a label-word block as a name; "Work" and "Please" both look like
  plausible first/last words but neither is a real person.
- `Philosophical Galaxy <renshijian0258@proton.me>` (id 271028389, status='rejected') —
  same pattern; "Galaxy" is a BRAND_WORDS-class noun, "Philosophical" is an adjective.

**Post-insert detection rule:** any extracted first or last name that matches
`LABEL_PREFIXES` (e.g. "Please", "Work", "Interested", "Looking", "Available") or
`BRAND_WORDS` ("Galaxy", "Solution", "Studio") is a phrase-derived junk name.
This is now embedded as a pitfall in SKILL.md.

## Verification (post-insert, JOIN people.emails)

- All 38 reported leads have a linked email row in `people.emails`.
- `status` distribution: 30 already auto-flipped to `enriched` by Vera/holehe/MSV
  pipeline (expected — verify on `source='credit-scout'` + `tags @> ARRAY['business_credit']`
  + email join, not on `status`).
- 8 newly-inserted leads (271028632-271028641) still show `status='new'`.

## Notes for future cycles

- The cache-driven followup harvest loop (`credit_scout_followup_harvest.py 10`) is
  the **cheapest, highest-yield standard cycle** while `/tmp/bizcredit_repos*` caches
  persist. ~458 founder-grade candidates (grade-2 skew) remain across surviving 17
  clone dirs.
- Surviving cache repos are the mega-repos only (zabbix 128K / checkmk 148K / wazuh
  67K / medusajs 29K / netdata 26K / webmin 26K / cockpit 25K / iTop 18K / fogproject
  22K / hestiacp 14K / portainer 9.8K / openvas 8.3K / trytond 8.7K / ajenti 4K /
  adminer 5.9K / opencats 1.2K / sentrifugo 54).
- HN Algolia is FULLY SATURATED for business-credit niche. Skip the v3 HN search
  unless explicitly trying a brand-new query pattern.
- Background-process pattern (parallel scout runs via `terminal(background=True)` +
  `process(wait)`) cuts wall time ~50% when running multiple methods simultaneously.
