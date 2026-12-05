# Cycle #459 — Fremont New Metro + San Jose Re-rotation + Dead-Metro Map (2026-08-17)

10 deployed (#4412-#4421), 2,794 total leads, 103 straight full-capacity cycles (#357-#459).
4 Grade A (Lynn Cheng, DJ Fields/1Body, Dr. Allison Ross, Tommy/Nextdoor) + 6 Grade B.
Fremont new metro opened, San Jose re-rotation, Belmont opened, Fresno tail 3/5 cleared.

## Technique: fast dead-metro detection via HTTP status code

intently.co returns **HTTP 302 → `https://intently.co/`** for any city/category it has
NO listings for — it does NOT return an empty 200 page. The batch `intently-scrape.py`
script only reports "0 cards" for a dead metro (it follows the redirect and parses the
homepage), which is indistinguishable from a valid-but-empty page.

Triage candidate metros with a one-line status check BEFORE a full scrape:

```bash
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
curl -s -o /dev/null -w "%{http_code}\n" -A "$UA" \
  "https://intently.co/suppliers/United+States/<City>/<Category>"
# 302 = dead metro (skip immediately); 200 = viable (proceed to scrape)
```

Cycle #459 swept 19 candidate metros in one pass and confirmed all dead in seconds.

## CA coverage now fully mapped (19 more dead metros confirmed #459)

Stockton, Modesto, Bakersfield, Concord, San Bernardino, Ventura, Santa Barbara,
Huntington Beach, Ontario, Chula Vista, Newport Beach, Costa Mesa, Torrance, Oxnard,
Lancaster, Thousand Oaks, Hayward, Carlsbad, Redondo Beach = all 302 dead.
Combined with prior dead ends (Palo Alto, Mission Viejo, Pasadena, Fullerton, Berkeley,
Santa Rosa, Walnut Creek), intently.co CA coverage is essentially exhausted. Fremont was
the last untapped Bay Area metro. Remaining viable: Long Beach (13 massage cards,
re-rotate), Fremont tail (acupuncture/physio), San Jose re-rotation.

## City-name collisions (extends location-check)

- "Fremont" → also Fremont (Seattle WA neighborhood) — fremontchiropractic.com is
  Seattle (206 area code), NOT Fremont CA.
- "Glendale" → also Glendale AZ (Phoenix suburb, 623/602) + Glendale Heights IL.
- "Riverside" → also Riverside MA (Newburyport/Medford), Riverside NJ, Riverside
  Canada (.ca domains).
Always confirm CA via title "City, CA" + CA area code before deploying.

## Dedup catches this cycle (6 already-deployed emails)

maria@msmassages.com (#4359), nancy@gochinesemedical.com (#4348), drforsterdc@gmail.com,
brobergpt@gmail.com, cruzvc@yahoo.com. Riverside/Glendale were ALREADY opened in
#452/#453 — re-scraping them surfaces already-deployed leads + heavy AZ/out-of-market
contamination. Check the deployed file AND the reference State section before treating a
re-scraped metro as "new".

## Pitfall: unescaped pipes in `grep -cE '^|||||| '` count EVERY line

In ERE, `|` is alternation, so `grep -cE '^|||||| '` = `^(empty)|(empty)|...` and matches
every line → returns the TOTAL line count (16,643), NOT the 6-pipe entry count (1,002).
This silently corrupts the "6-pipe count unchanged" hygiene check and can read as a
catastrophic insertion failure. Fix: use BRE (`grep -c '^|||||| '` — pipes are literal)
or escape the pipes in ERE (`grep -cE '^\|\|\|\|\|\| '`). The single-pipe entry count
(`grep -cE '^\| [0-9]+ \|'`) is fine as-is because its `\|` is already escaped.
