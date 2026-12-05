# Cycle #499 -- Austin + Dallas + Houston TX Opened (10) -- 3,235 Total

**Deployed:** #4810-#4819. 10 Grade B (personal emails). 3 new TX metros opened (first beyond San Antonio). 143 straight cycles (#357-#499).

## KEY TECH LESSON -- intently.co URL metro is CITY NAME ONLY

The intently.co supplier URL format is:
`https://intently.co/suppliers/United+States/<City>/<Category>`

The metro segment is the **city name only** -- NOT "City+State". Using `Austin+TX` returns an empty page (0 cards, no error). Using `Austin` returns the listings.

- WRONG: `.../United+States/Austin+TX/Chiropractor` -> 0 cards
- RIGHT: `.../United+States/Austin/Chiropractor` -> 5 cards

This burned ~2 debug cycles this run. Always test with `curl -s ... | grep -oP 'Browse \d+ listed'` before writing the full probe script.

## CONTAMINATION PATTERN (intently.co name-collision)

intently.co lists suppliers whose BUSINESS NAME contains the metro word, even if they're in a DIFFERENT city. Confirmed this cycle:

- "Austin Family Chiropractic" -> actually San Jose CA (phone 408-294-2894)
- "Dr. Austin / Austin Family Chiropractor" -> actually Virden IL
- "Milk & Honey Spa" -> listed under Houston but front-card says "salon services in Austin, H"

**Always read the front-card text** (the "More info About <domain> <business> | <city> | <zip>" line) and verify the CITY before deploying. The phone area code is a secondary cross-check (512 = Austin, 214/469/972 = Dallas, 713/281/832 = Houston; 408 = San Jose, 217 = Virden IL).

## Parse structure

Pin cards are `<div class="pin__front" id="pin_<id>">` (biz name + domain + city) and `<div class="pin__back" id="pin_sr_back_<id>">` (email + phone). Email is in `mailto:` and domain is in the `website=` param of the email link's onClick. Match front/back by numeric id.

Working extractor: `/tmp/intently_probe.py` (email/phone/domain) + `/tmp/intently_front.py` (adds front-card text). Both parse via `re.split(r'id="pin_sr_back_(\d+)"', html)`.

## Deployed (10)

| # | Name | Profession | Metro |
|---|------|-----------|-------|
| 4810 | Dr. Bary | Chiro/Acup/Neuro | Austin (drbary.com) |
| 4811 | Dr. Yuxin He | Acupuncturist | Austin (drhe.net, 20+ yr) |
| 4812 | Dr. Mark Harris DC | Chiropractor | Dallas (Trinity Mills) |
| 4813 | Dr. Meng-Sheng Lin DOM | Acupuncturist | Dallas (Dallas Acupuncture Center) |
| 4814 | Dallas Acupuncture Clinic | Acupuncturist | Dallas |
| 4815 | Chiropractic Center Houston | Chiropractor | Houston |
| 4816 | Wen Lung Wu | Acupuncturist | Houston (Houston Acupuncture & Herb) |
| 4817 | Oriental Art of Healing | Acupuncturist | Houston |
| 4818 | River Oaks Thai Massage | Massage | Houston |
| 4819 | Oasis Massage Salon | Massage | Houston |

## Remaining fresh (carry to #500)

- **Dallas:** Pain Free Dallas (info@ skip), SW Acupuncture (info@ skip), Dr Ellee Carlson (info@ skip).
- **Houston:** AcuHerbXia (acuherbxia@gmail.com, 713-269-8755), Elevation Massage (upliftmbs@gmail.com), KALE Functional Medicine (support@ skip), Houston Acupuncture (office@ skip).
- **Austin:** Family Health Chiro (info@ skip), Milk & Honey Spa (reservations@ skip).
- Categories NOT yet probed for these metros: Dietician, Psychologist, Pilates Class, Personal Trainer, Hypnotherapist (all known personal-email yielders per Atlanta reference).

## Proven category list (personal-email yielders, from Atlanta cycle)

Chiropractor, Dietician, Psychologist, Pilates+Class, Hypnotherapist, Acupuncture+Services, Massage+Therapy.
