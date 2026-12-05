# Cycle #498 — Five Fresh Metros Opened + SLC Reserve Stale Discovery

**Deployed:** 10 leads (#4800-#4809). 6 Grade A + 4 Grade B.
**Total:** 3,225 leads. **Streak:** 142 straight cycles (#357-#498).

## The Key Discovery: #497's SLC Reserve Was STALE

The #497 cycle's "Reserve Pool Status" listed **Salt Lake City UT** as
"RICHEST -- 56 cards, ~25 clean" with 4 Grade A name@branded leads flagged
for #498 deployment (drbrown@creeksidechiro.net, jenny@saltcitybodyworks.com,
ariane@deeptissuehealing.com, rachel@painfreeslc.com).

**All 4 were ALREADY deployed in Cycles #484-#486** as:

| Email | Already deployed as |
|-------|---------------------|
| drbrown@creeksidechiro.net | #4662 Creekside Chiropractic |
| jenny@saltcitybodyworks.com | #4663 Salt City Somatics |
| ariane@deeptissuehealing.com | #4665 Deep Tissue Healing |
| rachel@painfreeslc.com | #4682 Finest Acupuncture |
| drvanslooten@gmail.com | #4674 Holladay Chiropractic |
| dralexiswien@gmail.com | #4675 Dr. Alexis Wien |
| greatbasinchiropractic@hotmail.com | #4673 Great Basin Chiro |
| saltlakeacu@gmail.com | #4683 Salt Lake Acupuncture Clinic |

This is the **Cycle #450 pitfall repeating**: reserve-pool text in prior
cycle blocks lists candidate emails verbatim, and a whole-file grep returns
false positives. **The #497 probe re-harvested SLC (already deployed #484-486)
and re-listed those leads as "fresh reserve" without a deployed-entry dedup.**

**Fix applied this cycle:** dedup EVERY reserve email against DEPLOYED-entry
lines only, before writing:

```bash
grep -E '^\|' leads-found.md | grep -F '**' | grep -ciF '<email>'   # want 0
```

This is the ONLY reliable dedup. It caught 9 stale SLC entries + 4 stale ABQ
entries (atchley/abqneck/bluorchid/indigohealing, already #484-486) + 1 stale
El Paso entry (theomacupuncture).

## What Actually Deployed (all fresh, live-verified via curl this cycle)

| # | Name | Metro | Grade |
|---|------|-------|-------|
| 4800 | Kirsti Reed, DOM | Albuquerque NM | A |
| 4801 | Katrina RA (Innovative Massage) | Albuquerque NM | A |
| 4802 | Mary Zhang | Kansas City MO | A |
| 4803 | Michael Taylor, DC (Marion Medical) | Tulsa OK | A |
| 4804 | Dr. Joel Sellmeyer | St Louis MO | A |
| 4805 | Troy (SOMA Therapeutic Massage) | St Louis MO | A |
| 4806 | Dr. Phillips (36yr, Chiro Nutrition) | San Antonio TX | B |
| 4807 | Dr. Michael Holloway | San Antonio TX | B |
| 4808 | Dr. Shui-Lian Yu | Rio Rancho NM | B |
| 4809 | Robert Baldwin (Baldwin Massage) | San Antonio TX | B |

All 10 re-verified via `curl` on intently.co category pages before writing
(name/email/domain/phone re-confirmed). Phones present on 9/10 (Kirsti Reed
card had no phone in raw HTML — noted, no phone written).

## Live-Verify Pattern (reusable)

```python
# curl each metro/category, split on '<div class="pin effect__click',
# extract domain (word-break:break-all;">DOMAIN</div>),
# email (mailto:...), title (<a rel="nofollow" ...>TITLE</a>), phone (regex).
```

Reference script: `/tmp/gb_verify.py` (this session). Metro/category pairs
that worked: San Antonio (Chiropractor/Massage Therapy/Acupuncture Services),
Albuquerque (Acupuncture Services/Massage Therapy), Kansas City (Acupuncture
Services/Chiropractor), Tulsa (Chiropractor), St Louis (Chiropractor/Massage
Therapy).

## Reserve Pool for #499 (dedup-verified fresh)

- **San Antonio (4):** advanced.care@hotmail.com, medmassagekg@sbcglobal.net,
  beijingacupuncture.sa@gmail.com, jamiemontelongo@satx.rr.com
- **Albuquerque (2):** soulacupuncture@gmail.com, redrootschedule@gmail.com
- **Kansas City (3):** met@tomlinsonchiro.com, kcfitnesslink@gmail.com,
  astatlermt@gmail.com
- **Tulsa (2):** fikechiro@sbcglobal.net, ibercak@yahoo.com
- **St Louis (2):** hamanshealinghands@gmail.com, jmclemons@sbcglobal.net
- **OKC (2):** frontdesk@familytreechiropractic.com,
  balancedcarechiromwc@gmail.com
- **El Paso/Wichita tail (~14):** rc.chiropractic@yahoo.com,
  shannondufour@yahoo.com, bodyworksep@gmail.com,
  elpasowellnessassociates@gmail.com, acusonoma@gmail.com,
  elpasotx@basecampfitness.com, vranachiropractic@gmail.com,
  chiropracticjordan@gmail.com, cwenui@yahoo.com, bohemiamgmt@gmail.com,
  apexwichita@gmail.com, nathanwadsworth5@gmail.com,
  d.rob.fitness913@gmail.com, primalfitness316@icloud.com

## Next Cycle Strategy (#499)

1. Finish the 6 fresh metros' reserve (~15 leads).
2. El Paso/Wichita Grade B tail (~14 fresh).
3. Probe NEW Texas metros: Austin, Dallas, Houston (intently.co density high,
   untapped beyond San Antonio).
4. Minneapolis branded deep-verify (10 held sync-gap-repair local-parts).
