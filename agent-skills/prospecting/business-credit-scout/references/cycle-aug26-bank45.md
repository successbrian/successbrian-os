# Cycle Aug 26 — Bank #45 (web hosting CPs + server admin + security monitoring)

**Theme:** Web hosting control panels, server admin panels, ITSM/imaging,
security monitoring, and IT monitoring. Committers are web hosts, MSPs,
MSSPs, IT consultants, and independent server operators — founder-grade
business owners. Continues the MSP/IT-service vein opened in bank #44.

**Result: 10 clean grade-3 leads inserted** (ids 268478042–268478051).
14 repos attempted → 11 cloned OK → 2,309 unique valid emails →
384 founder-grade (grade>=2) → top 10 inserted, all grade 3
(surname-in-personal-domain).

## Bank composition

| Repo | Status | Author lines |
|------|--------|--------------|
| hestiacp/hestiacp | ok | 14,149 |
| CyberPanel/CyberPanel | **REPO_GONE** | — |
| ispconfig/ispconfig3 | **REPO_GONE** | — |
| webmin/webmin | ok | 25,608 |
| ajenti/ajenti | ok | 4,099 |
| cockpit-project/cockpit | ok | 25,163 |
| Combodo/iTop | ok | 18,507 |
| fogproject/fogproject | ok | 21,736 |
| wazuh/wazuh | ok | 67,781 |
| greenbone/openvas | ok | 8,276 |
| netdata/netdata | ok | 25,981 |
| checkmk/checkmk | ok | 148,489 (largest repo mined to date) |
| realclouds/rport | **REPO_GONE** | — |
| portainer/portainer | ok | 9,759 |

## DEAD-owner notes (retire from future banks)

- `CyberPanel/CyberPanel` — auth-prompt gone (deleted/renamed/private)
- `ispconfig/ispconfig3` — auth-prompt gone
- `realclouds/rport` — auth-prompt gone

## Inserted leads (all grade 3, verified via people+emails join)

| id | Name | Email |
|----|------|-------|
| 268478042 | Arturo Blanco | ablanco@ablanco.es |
| 268478043 | Adam Herzog | adam@herzogsc.com |
| 268478044 | Adam Pardyl | adam@pardyl.com |
| 268478045 | Adrien Nayrat | adrien.nayrat@anayrat.info |
| 268478046 | Alexandros Ioannides | alex@ioannides.net |
| 268478047 | Alex Romanov | alex@romanov.ws |
| 268478048 | Andrew Lau | andrew@andrewklau.com |
| 268478049 | Andrew Pearson | andrew@apearson.io |
| 268478050 | Andrew Shadura | andrew@shadura.me |
| 268478051 | Angus Warren | angus@warren.bz |

## Notes

- `sentry/self-hosted` was a candidate (flagged un-mined in SKILL.md) but
  dropped pre-run as corporate-heavy (same class as ClickHouse/percona).
  netdata + checkmk kept and both productive.
- checkmk at 148K author lines cloned fine with `--filter=blob:none
  --no-checkout` full-history — no timeout (unlike ClickHouse in bank #38).
- `surname_in_email()` uses LOCAL-part-only test (bank #25 fix) — no
  company-domain false grade-3s this cycle.
- 374 founder-grade candidates remain un-inserted (MAX_INSERT=10 cap);
  a follow-up pass on the cached clones in /tmp/bizcredit_repos45 can
  harvest more without re-cloning.

## Follow-up harvest (Aug 26 cron #2)

Re-ran the pipeline against the cached clones (no re-clone). Inserted **18 more
grade-3 leads** (ids 269041583–269041602), all surname-in-personal-domain:
Arda Beyazoglu (beyazoglu.com), Ben Yanke (benyanke.com), Chris Eskow
(chriseskow.com), Chris Wiggins (chriswiggins.co.nz), Christian Bricart
(bricart.de), Christopher Bock (bocki.com), Clint Armstrong
(clintarmstrong.net), Curtis Mattoon (cmattoon.com), Costa Tsaousis
(tsaousis.gr), Robert Dahlem (rdahlem.de), Dan Garthwaite (garthwaite.org),
Dario Corti (dariocorti.com), Dennis Lassiter (lassiter.de), Derrick Hammer
(derrickhammer.com), Joris Vervuurt (joris-vervuurt.com), David Muckle
(dvdmuckle.xyz), Eric Andrechek (andrechek.com), Federico Krum (krum.com.ar).

~356 founder-grade candidates remain un-inserted in the cached clones
(/tmp/bizcredit_repos45). Another follow-up pass can harvest more with zero
re-clone cost — the insert loop now walks the full candidate list (not just a
top-N slice) and stops after hitting the net-new cap.

## Second follow-up harvest (Aug 26 cron #3)

Third pass over the same cached clones (still zero re-clone). Inserted **10 more
grade-3 leads** (ids 269044291–269044300), then post-insert correction:
- **Rejected** Felix Ogris (`fjo@t480.intra.ogris.net`) — ThinkPad t480 +
  `.intra.` internal subdomain = laptop-hostname git config, NOT a deliverable
  email. Added `.intra.` segment block to `valid_email` in credit_scout_v3.py.
- **Name-fixed** "Van Steenbeek" → "Frans-Jan Van Steenbeek"
  (`frans-jan@van-steenbeek.net`) — hyphenated first name `Frans-Jan` was dropped
  by `split_name`'s `w.isalpha()` filter, leaving the Dutch surname prefix "Van"
  as a false first name.

Net clean leads: **9** (ids 269044292–269044300). ~340 founder-grade candidates
still remain un-inserted; a fourth pass can keep harvesting (grade-2 free-mail
`first.last` dominates the remaining tail).

## Next candidates (un-mined, same vein)

- `virtualmin/webmin` ecosystem modules, `froxlor/froxlor`, `vestacp` fork
  `serghey-rodin/vesta`, `aaPanel`, `cloudpanel-ce/cloudpanel`
- Security: `Security-Onion-Solutions/securityonion`, `TheHive-Project/TheHive`,
  `MISP/MISP`, `opensiem`
- MSP/monitoring: `librenms/librenms`, `observium`, `Cacti/cacti`,
  `munin-monitoring/munin`, `smokeping`
