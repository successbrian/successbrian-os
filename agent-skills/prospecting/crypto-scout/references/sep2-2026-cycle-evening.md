# Sep 2, 2026 Cron Cycle (Evening) — 10 Clean Leads, 0 Junk

## Cycle Stats
- **59 repos cloned** (galacticcouncil 404, skipped)
- **2,463 valid candidates** from clone phase (476.2s)
- **915 after email dedup** (1,548 dupes removed)
- **571 after intra-dedup**
- **221 after name-collision check** (~350 already-in-DB names caught)
- **210 after name dedup within set**
- **10 selected → 10 inserted → 10 verified**
- **Runtime:** ~476s clone phase + dedup/insert ≈ 520s total (~9 min — faster than the ~1000s baseline; no clone timeouts this cycle)
- **Junk rows:** 0 — second consecutive fully-clean cycle (no cascade-deletes required)

## Leads Inserted (IDs 287029752–287029761)
| ID | Name | Email |
|----|------|-------|
| 287029752 | Joonmo Yang | dev@remagpie.com |
| 287029753 | Nils Loewen | nilswloewen@gmail.com |
| 287029754 | Gert-Jaap Glasbergen | gertjaap@gertjaap.org |
| 287029755 | Josu Goñi | josu_z@hotmail.com |
| 287029756 | RJ Rybarczyk | rj@rybar.tech |
| 287029757 | Giulio Lombardo | giulio.lombardo@gmail.com |
| 287029758 | Chris Capobianco | chris.capobianco@greenbricklabs.com |
| 287029759 | Luca Venturini | luca@yepa.com |
| 287029760 | Lenny Maiorani | lenny@colorado.edu |
| 287029761 | Alistair Mann | al+tfl@pectw.net |

## Quality Notes
- 0 junk rows — no org-keyword surnames, no single-char names, no pseudonyms, no role-account emails (independent post-insert query returned empty)
- All 10 emails attached to person rows (JOIN verified)
- Minor flags (kept, not junk): `dev@remagpie.com` (role-ish local-part but personal domain + named person Joonmo Yang), `RJ Rybarczyk` (initial-style first name, real Bitcoin dev), `al+tfl@pectw.net` (plus-address but real 2-token name), `chris.capobianco@greenbricklabs.com` (company domain but named employee)

## Watch Items
- Email table loaded **2,540,252** rows this cycle (full-dump dedup baseline; ~+2,171 vs prior cycle)
- Saturation unchanged: ~37% collision rate on candidate set — clone pool remains heavily mined; mining fresh repos before next cycle is still the highest-leverage action
- No clone timeouts this cycle (neutron-org/neutron + osmosis-labs/osmosis both cloned OK, unlike the prior run)
