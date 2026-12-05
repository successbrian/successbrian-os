# Cycle #453 — Bay Area Expansion Opened (Oakland + SF) + LA Osteo Re-rotation + OC Tail

Deployed 2026-08-17. 10 leads (#4352-#4361), 2,734 total, 97 straight cycles.

## What worked

- **Bay Area (Oakland + SF) is a FRESH metro.** Oakland personal-trainer
  (`Personal+Trainer`) and massage (`Massage+Therapy`) category pages were
  rich — produced 5 of this cycle's 10 leads (Hana/Melt Massage, Maggie/Oakland
  Body Therapy, Alison/Truve, Mia/CRUfit, + Peter/Regular Exercise in SF).
  Oakland is the richest trainer/massage well of the expansion so far.
- **LA osteopath re-rotates.** The `Los+Angeles/Osteopath` page re-scraped
  after #452 yielded 2 fresh (Dr. B/Center For Digestive Healing,
  Mission Osteopathy). Note: the #452 osteopaths (greg@crosscor.com,
  kodama@ohanaosteopathy.com) still appear on the page — dedup by email
  removed them correctly.
- **OC tail extended:** Glendale massage (Maria), Redondo Beach neuromuscular
  (Michelle Hadley — surfaced on the Anaheim massage page), Anaheim chiro
  (Dr. Michaelsen / Anaheim Spine).

## Card-parse corrections this cycle

- The name anchor text is `"Category | Business Name | United States"` (take
  the 2nd `|` field). Some cards have HTML entities (`&#045;`, `&amp;`,
  `&#8211;`) in the title — strip them.
- `mailto:` extraction is reliable; ~1/3 of cards carry one.

## Grading edge cases hit

- `@me.com`, `@sbcglobal.net`, `@att.net`, `@msn.com`, `@verizon.net`,
  `@rr.com`, `@mac.com` are Apple/ISP personal domains → Grade B (not A).
  A naive "branded-domain" check that only matches the displayed card domain
  will mis-grade these as A. `dr.michaelsen@me.com` is Grade B name-verified.
- `@sentry.io` / `@*.ingest.*.sentry.io` = Sentry telemetry noise → SKIP.
- `@domainempire.com`, `@secretmedianetwork.com`, `domainsales@` = domain
  flipper / media network → SKIP.
- `la@secretmedianetwork.com` (Secret LA) is a media listicle site, not a spa.
- Location-mismatch noise on CA pages: Glendale AZ (denverymca.org,
  fierceandfitaz, lionhartfitness, acupunctureaz), Milwaukee (inhealthservices),
  Troy MI (peakphysiquetroy). The `Glendale` city slug returns Glendale AZ
  personal-trainer listings, NOT Glendale CA — only the massage/acupuncture
  categories were CA. Watch this for `Glendale` specifically.

## Dedup note

25 fresh from 128 email-bearing cards (after catch-all + noise filtering).
Deployed the 8 Grade A + 2 Grade B. Remaining fresh carry-forward (Grade B
tail) is listed in the cycle block's Reserve Pool Status — Oakland/SF/Anaheim/
Glendale Grade B is the #454 harvest pool.

## Next (#454)

1. Oakland Grade B deep tail (Thai massage, holistic touch, + re-scrape
   acupuncture/chiro for rotation-fresh cards)
2. SF + Palo Alto (open Palo Alto acupuncture/massage/trainer — untapped)
3. LA re-rotation (pilates/personal-trainer/chiropractor)
4. OC deep tail (Mission Viejo, Pasadena, Fullerton, Anaheim)
5. Psychology Today fallback (77 reserves)
