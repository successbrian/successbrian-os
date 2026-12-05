# Sep 2, 2026 Cron Cycle — 10 Clean Leads, 0 Junk

## Cycle Stats
- **59 repos cloned** (galacticcouncil 404, skipped)
- **2,463 valid candidates** from clone phase
- **935 after email dedup** (1,528 dupes removed)
- **231 after name-collision check**
- **220 after intra-set dedup**
- **10 selected → 10 inserted → 10 verified**
- **Runtime:** ~1000s (~17 min)
- **Junk rows:** 0 (first fully clean cycle since org-keyword auto-filter landed)

## Leads Inserted
| ID | Name | Email |
|----|------|-------|
| 286784746 | U-Zyn Chua | chua@uzyn.com |
| 286784747 | Yahia Chiheb | chihebyahia@gmail.com |
| 286784748 | Filip Gospodinov | f@gospodinov.ch |
| 286784749 | Miguel Herranz | miguel@ipglider.org |
| 286784750 | Micky Chan | michan@redhat.com |
| 286784751 | Jan Beich | jbeich@FreeBSD.org |
| 286784752 | Dominik Spicher | dominik.spicher@inacta.ch |
| 286784753 | Ava Barron | mztriz@gmail.com |
| 286784754 | Franck Royer | franck@coblox.tech |
| 286784755 | Nathan Marley | nathan.marley@gmail.com |

## Quality Notes
- 0 junk rows — no org-keyword surnames, no pseudonyms, no role-account emails
- Pre-flight: `rm -rf /tmp/cs_fresh_targeted` + terminated idle PG connections
- 2 repos timed out during clone phase: `neutron-org/neutron`, `osmosis-labs/osmosis` (~180s each)
- High collision rate continues (~350+ already-in-DB names caught from 935 candidates)

## Watch Items
- Email table loaded **2,538,081** rows this cycle (full-dump dedup baseline)
- Saturation signal: ~37% collision rate on candidate set — clone pool is heavily mined; consider adding fresh repos before next cycle
