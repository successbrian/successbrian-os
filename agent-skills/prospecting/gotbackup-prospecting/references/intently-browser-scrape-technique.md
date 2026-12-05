# intently.co Browser-Scrape DOM Technique (Cycle #445)

Proven during Heartbeat #445 (San Diego deep categories: acupuncture /
hypnotherapy / ayurveda / massage / energy healing). This is the canonical
way to harvest the intently.co WEBSITE listings (the California metros that
are NOT in the DB).

## URL structure

`https://intently.co/suppliers/United+States/<City>/<Category>`

- City uses `+` for spaces (`San+Diego`, `Los+Angeles`, `San+Jose`).
- Category slugs (confirmed working, from the "Related services" link list):
  `Acupuncture+Services`, `Ayurveda`, `Chinese+Medicine+Services`,
  `Chiropractor`, `Dietician`, `Hypnotherapist`, `Hypnotherapy+Services`,
  `Massage+Therapy`, `Osteopath`, `Personal+Trainer`, `Physiotherapist`,
  `Pilates+Class`, `Psychologist`, `Reflexology+Services`,
  `Spiritual+Healing+Services`, `Sports+Massage+Services`.
- The page title shows the true count (e.g. "24 Acupuncturists in San Diego").
  "N people available right now" is a smaller subset — trust the card list.

## Card structure (flip cards)

Each supplier is a `div.pin` (class `pin effect__click`), a FLIP card with a
front (name link + "More info" button + image) and a back (`.pin__back`)
holding the contact info. The email and phone are `<a href="mailto:">` and
`<a href="tel:">` links that DO NOT appear in the accessibility snapshot —
you MUST extract them via `browser_console`, not `browser_snapshot`.

## FASTER: curl works — no browser needed (Cycle #447 discovery)

The mailto/tel links ARE present in the raw HTML returned by `curl`
(they live in the `pin__back` flip-card markup, which is server-rendered
and merely hidden with `visibility:hidden`). So you can batch-scrape many
category pages with curl + regex instead of browser_navigate +
browser_console (one round-trip each). Proven Cycle #447:

```bash
curl -s --max-time 25 "https://intently.co/suppliers/United+States/Los+Angeles/Personal+Trainer" \
  -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36" -o page.html
```

**SPLIT PITFALL (Cycle #448):** the card wrapper is
`<div class="pin effect__click" id="pin_NNN">`, but inside each card are the
flip faces `<div class="pin__front">` and `<div class="pin__back">`. A naive
split on `class="pin` ALSO matches `pin__front`/`pin__back`, mangling every
card (name/domain land in the next fragment). Split specifically on
`<div class="pin effect__click"` (27 cards on the Personal Trainer page),
never on the bare `class="pin` prefix. Then per-card regex: name anchor
`class="visible_link"[^>]*>.*?<a[^>]*>(.*?)</a>` (text is
"Category | Business Name | United States" — take the 2nd `|` field),
domain `word-break:break-all;">\s*([^<]+?)\s*</div>`, email `mailto:([^"'?]+)`,
phone `tel:([^"'?]+)`.

Then split each card on `<div class="pin effect__click" id="pin_NNN">`
and per-card regex: name link `id="sr_NNN" href="(http[^"]+)"[^>]*>(.*?)</a>`,
email `mailto:([^"'?]+)`, phone `tel:([^"'?]+)`. Name links and email/phone
are in DIFFERENT DOM positions, so always extract per-card (split on the
pin wrapper), never zip name/email/phone lists globally — that misaligns
by one when a card lacks an email. See /tmp/gb_extract.py pattern.

Catch-all grade list is broader than info@/admin@/hello@ — also skip
`contact@`, `reservations@`, `billing@`, `help@`, `getintouch@`,
`administration@`, `studio@`, `office@`, `booking@`, `enquiries@`,
`reception@`, and any web-dev/agency credit (e.g. `studio@mindsurfweb.com`,
`jonpinhorn.typedesign@gmail.com`). "House" / "flip" prefixes in a card
name are IMAGE ALT noise, not the business name — strip them.

## Extraction one-liner (run via browser_console after navigate)

```js
[...document.querySelectorAll('div.pin')].map(card => {
  const nameLink = card.querySelector('a[href^="http"]:not([href*="intently.co"])');
  const email = card.querySelector('a[href^="mailto:"]');
  const phone = card.querySelector('a[href^="tel:"]');
  return {name: nameLink?nameLink.textContent.trim().slice(0,70):'(none)',
          domain: nameLink?(nameLink.href.match(/\/\/(?:www\.)?([^\/]+)/)||[])[1]:null,
          email: email?email.href.replace('mailto:',''):null,
          phone: phone?phone.href.replace('tel:',''):null};
})
```

## Grading

- `name@branded-domain` (e.g. `samanthabull@parentyourmind.com`,
  `meredith@mohypnosis.com`, `deb@mosscenterforintegrativemedicine.com`) =
  Grade A. The local-part is a first/full name on the practice's own domain.
- `name-verified personal` (e.g. `wendy.hill@sbcglobal.net`,
  `ohm.woodworth@gmail.com`, `emisen@mac.com`) = Grade A/B.
- `business-name personal` (e.g. `theomacupuncture@gmail.com`) = Grade B.
- `info@` / `admin@` / `hello@` / `contact@` / `staff@` catch-all = Grade C SKIP.
- `dave@lab6.com`-style mismatches (web-dev agency domain) = SKIP — developer
  credit, not the business.
- Location mismatch (e.g. a "Sequim WA" card on a San Diego page) = SKIP.

## Yield note

~40-60% of cards have an email at all; of those, only ~30-40% are Grade A/B.
A single category page (10-34 cards) typically yields 2-4 Grade A leads, so a
full 10-lead cycle needs ~4-5 category pages. San Diego acupuncture (34 cards)
and hypnotherapist (12 cards) were the richest; ayurveda (13) and massage (16)
were thinner.
