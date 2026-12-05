# Cycle #552 -- Gate Correction + NEW Multi-Profession Vein

**Date:** 2026-08-24, Heartbeat #552 (deployed #5347-#5356: 5 nurses + 2 CO DORA + 2 NV/RED + 1 AZ/ADRE). 196 straight cycles, 3,772 total.

## Deployment

- **fresno_search nurses (5):** Nadia Vaipan (nadia9782@sbcglobal.net), Rafael Teran (rafael.teran@cs.com, Grade A), Connie Folk (cfolk2@yahoo.com), Denise Yang (denisey1986@gmail.com), Gurpreet Sandhu (sandhu_gurpreet@hotmail.com).
- **CO DORA (2):** Jennifer Vitella (jvitella@earthlink.net), Evelin Kahre (evelink@hotmail.com).
- **NV/RED (2):** Erica Fana (efana@yahoo.com), Frank Sator (fsator@iwon.com).
- **AZ/ADRE (1):** Stephanie Gordon (stephanieg818@gmail.com).

## CRITICAL: The stale #541 token gate was OVER-REJECTING

The `references/cycle-541-roster-drawdown.md` name-match code is **STALE**. Its lead-token
check (`if len(lead_norm) >= 3 and lead_norm != first: return False`) treats every
`fi+last` concatenation (e.g. `gbatth`, `cbrown`, `efana`) and `first+li` concatenation
(e.g. `evelink`, `breannab`, `angelz`) as a "different given name" and rejects it. This
made the roster tracks look near-exhausted (~12 fresh) when the true fresh pool was ~65.

The **post-#543 REFINED gate** (documented in `cycle-543-nv-az-finish-expanded-whitelist.md`
and in the skill KEY TECH) uses **reduced-local-part EQUALITY**:

```python
def name_match(first, last, email):
    first, last = norm(first), norm(last)
    if not first or not last: return False
    local = norm(email.split("@")[0])       # strip ._-0-9 via norm()
    if not local: return False
    fi, li = first[0], last[0]
    accepted = {first, first+last, last+first, fi+last, first+li}
    return local in accepted
```

This cleanly accepts `first`, `first+last`, `last+first`, `fi+last` (`gbatth`),
`first+li` (`evelink`), while still rejecting stranger tokens (`irenedenisov`,
`courtneycarrier`, `johnharris`, `rdkingtut`). It is SIMPLER and MORE CORRECT than
the #541 token-splitting code. **Always use the EQUALITY gate.**

## True fresh pool (corrected gate, after dedup)

- fresno_search nurses: 24 (5 deployed, ~19 remain)
- ca_dre_roster: 15 (10 clean; 5 wrong-state Saint George/UT, Las Vegas/NV, Buckeye/AZ, Wayzata/MN, West Vancouver/BC)
- az_adre: 10 (7 clean; 2 wrong-state Newark CA; 1 deployed)
- nv_red_roster: 9 (2 deployed, 7 remain)
- co_dora_roster: 7 (2 deployed, 3 clean remain, 2 wrong-state Saint Louis MO / Argyle TX)

## NEW VEIN: fresno_search multi-profession (occupation filter swap)

`fresno_search` (source in people.people, 11,882 rows) is NOT just nurses. Swap the
`occupation ILIKE` filter for an instant new vein of HIPAA/data-heavy solo practitioners:

| occupation | fresh gate-passing |
|------------|--------------------|
| pharmacist | 54 |
| social worker | 28 |
| psychologist | 22 |
| dentist | 18 |
| physical therapist | 13 |
| physician | 8 |

All Central Valley CA, all with verified personal emails. **Pharmacist is the next
co-primary vertical (#553).** Reusable probe script: `/tmp/gb_probe_552.py`.

## Manual rejects still required (same as #543)

- Wrong-state cities (Saint George CA, Las Vegas NV on CA track, Newark CA on AZ track, Saint Louis MO on CO track, Argyle TX, Buckeye AZ, Wayzata MN, West Vancouver BC).
- Joke/nickname local-parts (rdkingtut, kangarakaroo, sksommerutah).
- Spouse/couple local-parts (eallenparker, xyangjess, pkschmidtwans).
- Borderline single-token generic emails (yang@ameritech.net for Yang Yang) -- hold.
