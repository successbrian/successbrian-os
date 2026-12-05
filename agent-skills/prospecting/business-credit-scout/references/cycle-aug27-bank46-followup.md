# Cycle Aug 27 — Bank #46 follow-up (harvest tail from cached clones)

**Result: 10 clean leads** — 9 new grade-3 (surname-in-personal-domain) from the
bank #46 cached-clone tail + 1 half-inserted lead recovered (Van Steenbeek).

Zero re-clone cost — `credit_scout_github_bank46.py` reuses the cached clones at
`/tmp/bizcredit_repos46` and iterates the FULL sorted candidate list, breaking
after the net-new cap. Pass harvested the next 10 grade-3 candidates after the
28 already-inserted top-N were skipped by email-dedup.

## Inserted (ids)

| id | name | email |
|----|------|-------|
| 269339785 | Christian Weiske | cweiske@cweiske.de |
| 269339786 | Dag Bakke | dag@bakke.com |
| 269339787 | Dan Langille | dan@langille.org |
| 269339788 | Daniel Nylander | daniel@danielnylander.se |
| 269339789 | Daniele Santi | daniele@santi.vr.it |
| 269339790 | Dave Hope | dave@hope.mx |
| 269339792 | David Ygland | david@ygland.se |
| 269339793 | Dennis Hildenbrand | dennis@dennishildenbrand.com |
| 269339794 | Andrea Draghetti | drego85@draghetti.it |

## Rejected (post-insert correction)

- **Dave Hope** duplicate (`dave@srvgen03.int.hope.mx`, id 269339791) — the second
  email is a server hostname (`srvgen03` = "server gen 03", `.int.` = internal
  subdomain), not a personal address. Same person as id 269339790
  (`dave@hope.mx`). Marked `status='rejected'` + email row deleted.

## Recovered half-inserted lead

- **Frans-Jan van Steenbeek** (id 269250734) — was a name-only row (`status='new'`,
  no email). The bank #45/#46 pipeline mangled the Dutch name: `split_name` drops
  the hyphenated token "Frans-Jan" (`w.isalpha()` is False on the hyphen) leaving
  `[van, Steenbeek]` → first="Van". Corrected to first="Frans-Jan",
  last="van Steenbeek", email `frans-jan@van-steenbeek.net` (surname "steenbeek"
  in personal domain = grade 3).

## Durable fix landed

- `.int.` internal-hostname segment added to `valid_email` in `credit_scout_v3.py`
  (alongside the existing `.intra.` block). `srvgen03.int.hope.mx` class: internal
  server hostnames using `.int.` as a subdomain segment, not a TLD.

## Notes

- 429 founder-grade candidates were found; ~419 remain un-inserted after this pass.
  A third pass can harvest more with zero re-clone cost.
- The concurrent enrichment pipeline flipped 9/10 of these from `status='new'` to
  `status='enriched'` within seconds — verify on `source` + email linkage, not
  `status`.
