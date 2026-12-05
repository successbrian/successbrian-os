# intently.co California Metro Pipeline — Methodology + State (Cycles #451-#456)

## Source

intently.co is a business directory (supplier listings). The CA metro wellness
categories are the ACTIVE pipeline (replaced exhausted DB sources ~#451).

URL format: `https://intently.co/suppliers/United+States/{City}/{Category}`
Category slugs: `Massage+Therapy`, `Chiropractor`, `Osteopath`, `Pilates+Class`,
`Yoga+Class`, `Acupuncture+Services`, `Reflexology+Services`, `Personal+Trainer`,
`Sports+Massage+Services`.

## CURL + parse (proven)

**Batch mode — preferred for multi-metro probes:**
`python3 scripts/intently-scrape.py "Sacramento/Massage+Therapy" "Fresno/Chiropractor" ...`
(loops cities/categories, prints JSON email-bearing candidates; see
`scripts/intently-scrape.py`). Single manual curl shown below for reference:

```bash
curl -s -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36" \
  "https://intently.co/suppliers/United+States/San+Francisco/Massage+Therapy"
```

- **Split cards** on `<div class="pin effect__click"` — NOT `class="pin"`
  (pin__front/pin__back cause false-splits).
- **email** = `mailto:([^"'?]+)`
- **phone** = `tel:([^"'?]+)`
- **domain** = `word-break:break-all;?">\s*([^<]+?)\s*</div>`
- **name/title** = `rel="nofollow"` anchor text, split on `|` (parts[1] is business name)

## Grading

- **Grade A** = `name@branded-domain` (email domain matches card domain)
- **Grade B** = personal free email (gmail/yahoo/hotmail/outlook/live/aol/icloud/
  protonmail/pm.me/sbcglobal/me.com/mac.com/comcast/att.net/msn.com/verizon.net/
  rr.com/mail.com)
- **Grade C** = role-based local part → SKIP: `info|admin|hello|contact|reservations|
  billing|help|getintouch|administration|studio|office|booking|bookings|enquiries|
  enquiry|reception|sales|support|noreply|frontdesk|connect|services|mgmt|appointments|
  enquir|optimum|sandiego|hypnosis|team|care|staff|welcome|mail|email|test|theteam|
  operations|inbox|general|us|accounts|inquiries|pr|marketing|guest|reserve|treatments`
- **Grade X** = noise/invalid → SKIP: `sentry|ingest|domainempire|domainsales|
  secretmedianetwork|secretlosangeles|typesetit|mindsurfweb|.ru$|.fitn$`

NOTE: FREE_EMAIL regex must not double-require a trailing dot for dotted domains —
`@(gmail|...|msn\.com|verizon\.net|rr\.com|mail\.com)\.` correctly matches `@gmail.com`
but MIS-grades `@msn.com`/`@verizon.net`/`@me.com` as A (branded). Harmless (A/B both
deployable) but don't rely on the A/B boundary for correctness.

## Location-check (CRITICAL — pages are contaminated)

Oakland/Osteopath page is HEAVILY contaminated with out-of-market listings (UK,
Canada/Ontario, Ireland, Detroit, Falls Church, Long Beach NY, etc.). Location-check
EVERY card before deploy:

- Title/city must be CA (or explicit CA city in name/about).
- Phone area codes: 415/510/628 (SF/Bay), 714/949/562 (OC/LB), 408 (SJ), 213/310/424 (LA).
- **Long Beach NY vs CA** — 516 area code = NY, NOT CA. 562 = CA.
- `.ca` / `.co.uk` / `.ie` domains = out-of-market.
- MISMATCH regex on name+about for non-CA metros (Arizona/Denver/Chicago/Seattle/
  New York/Texas/Florida/Portland OR/etc.).

## Name-enrichment (upgrade business-name Grade B → name-verified)

When a card's email is a business name (not a person), curl the business site and
regex for owner names:
- `Dr.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)` → "Dr. First Last"
- `<title>` often carries the owner name (e.g. "Dr. Katie Sokolski, Healing Arts Chiropractic")

Proven resolves (#455-#456): pinniw@aol.com→docbrian.net→Dr. Balbon;
bcanaheim@sbcglobal.net→bodycentrewellnessspa.com→Dr. Diana;
ultimatesportsmedicine@gmail.com→ultimatesportsmedicine.com→Dr. Allen Wood (5-DC group);
dr.sokolski@gmail.com→healingartschiro.com→Dr. Katie Sokolski;
truenorthioiflag@gmail.com→truenorthioi.com→Dr. Bridget Stiegler.

## Dedup

grep deployed ENTRY lines only (not whole-file — reserve-prose emails cause false
positives):
```bash
grep -E '^\|' leads-found.md | grep -E '\*\*' | grep -cF "$email"
```
Also last-name cross-ref: `grep -c '||||||.*Last'` + `grep -cF 'Last'` on deployed lines.

## Safe-append (leads-found.md)

NEVER write_file / text-mode Python write on leads-found.md. Pattern:
```bash
cd /home/successbrian/gotbackup-agent-output
cp leads-found.md leads-found.md.bak.cycleNNN && cp leads-found.md leads-found.md.bak
HOME=/home/successbrian sh -c 'printf "\n" >> leads-found.md && cat /tmp/gb_block_NNN.md >> leads-found.md'
```
Then `patch()` the 2 header lines + verify (each lead # exactly 1, no 7-pipe, 6-pipe
count unchanged at 1002).

## Dead ends (confirmed NO listings)

Palo Alto, Mission Viejo, Pasadena, Fullerton, Berkeley, Santa Rosa, Walnut Creek.
Remove from rotation.

**Cycle #459 confirmed 19 MORE dead metros (HTTP 302 → homepage, 0 listings):** Stockton,
Modesto, Bakersfield, Concord, San Bernardino, Ventura, Santa Barbara, Huntington Beach,
Ontario, Chula Vista, Newport Beach, Costa Mesa, Torrance, Oxnard, Lancaster, Thousand
Oaks, Hayward, Carlsbad, Redondo Beach. intently.co CA coverage is now FULLY MAPPED —
Fremont was the last untapped Bay Area metro. Remaining viable: Long Beach (13 massage
cards, re-rotate), Fremont tail (acupuncture/physio), San Jose re-rotation.

## State (Cycle #459 close, 2026-08-17)

- **2,794 total leads, 103 straight full-capacity cycles (#357-#459).**
- Deployed #458 (#4402-#4411): SACRAMENTO TAIL FINISHED (Rise Yoga, Oak Park Massage, Rize
  Therapy, Jennifer Robinson/Acupuncture, Pro-Health Acupuncture) + FRESNO NEW METRO OPENED
  (Dr. John B. Campise/Campise Chiro, Tammie/Fig Garden Village Spa, Karla Armenta/Quantum
  Therapy) + SANTA ANA OPENED (Back to Life Family Chiro) + LB reserve (Massage Long Beach).
  4 Grade A + 6 Grade B.
- **Reserve pool (fresh Grade A/B, carry forward):** sirimassage888@gmail.com (Siri Massage
  Sac), healingartsac@gmail.com (Thai Healing Arts Sac), preferredchirocenter@gmail.com
  (Preferred Chiro Clovis/Fresno), jrchiro@sbcglobal.net (Reyna Chiro Fresno),
  mindbodymassagespa4@gmail.com (Mind Body & Massage Spa Fresno), nataleebrauns7@gmail.com
  (Little Green Massage Fresno), yogacenteroffresno@gmail.com (Yoga Center of Fresno),
  drshahin_chiro@yahoo.com (OC Spine Clinic Santa Ana), phchiro4life@live.com (Pure Health
  Chiro Santa Ana), pirmannchiropractic@gmail.com (Pirmann Family Chiro Irvine),
  irvinefamilyacu@gmail.com (Irvine Family Acupuncture), painrelief159@gmail.com
  (Painrelief159 Irvine), edenacuclinic@gmail.com (Eden Acupuncture Irvine),
  thaimoonspa88@gmail.com (Thai Moon Spa Irvine), zenwellness92801@gmail.com (Zen Wellness
  Anaheim), westoaklandclinic@gmail.com (West Oakland Community Clinic). FLAG/hold:
  doctorlance@hotmail.com (Cool Chiro Sac — email/name mismatch), acupunctureinirvine@gmail.comw
  (malformed email), irvineneuro@mail.com (out-of-market 248). Dead ends: Berkeley, Santa Rosa,
  Walnut Creek, Palo Alto/Mission Viejo/Pasadena/Fullerton (all 0 listings).
- **Next (#460):** Fremont tail (Tran Clinic dr.chiroacu verify + acupuncture/physio
  re-scrape) + Fresno tail (Little Green Massage, Yoga Center of Fresno) + Irvine/Santa Ana
  tail (OC Spine, Pure Health, Pirmann, Thai Moon, Eden, Painrelief159, Irvine Family Acu) +
  OC/LB/SJ reserve (Zen Wellness Anaheim, West Oakland Clinic, Siri Massage, Thai Healing Arts
  Sac) + Long Beach massage re-rotation (13 cards). Psychology Today fallback: 77 held
  (Saint Paul p14-16, Minneapolis p18-19, Bloomington p7).
