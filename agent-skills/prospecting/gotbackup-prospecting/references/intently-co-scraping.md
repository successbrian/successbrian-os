# intently.co Website Scraping — URL Structure + Dedup Pitfalls

Discovered Cycle #450 (2026-08-17). This is the ACTIVE California metro pipeline
since Cycle #442. Saves the next cycle from re-discovering the URL scheme.

## URL Structure

Base: `https://intently.co/suppliers/United+States/<City>/<Category>`

- Spaces become `+` (both in city names and categories).
- Country is always `United+States` (NOT `USA` / `United+States+of+America`).
- City listing page (all categories): `/suppliers/United+States/San+Diego`
- Category listing page: `/suppliers/United+States/San+Diego/Chiropractor`

### Category names (exact, case-sensitive, `+` = space)

- Chiropractor
- Osteopath
- Personal Trainer
- Dietician (note spelling: DIETICIAN, not Dietitian)
- Physiotherapist
- Reflexology Services
- Acupuncture Services
- Ayurveda
- Hypnotherapist (and separately `Hypnotherapy Services` — both exist)
- Massage Therapy
- Sports Massage Services
- Pilates Class
- Psychologist
- Yoga Class

### California metros in rotation

San Diego (~480 listings), San Jose (~444), Los Angeles (~440), plus nearby-city
tails: Anaheim, Long Beach, Glendale, Orange County, Santa Ana, Irvine, Riverside,
Mission Viejo, Martinez/Bay Area, Palo Alto.

## Card parsing

```
curl -s -A "<UA>" "https://intently.co/suppliers/United+States/San+Diego/Chiropractor"
```

- Split cards on `<div class="pin effect__click"` — NOT on `class="pin` (that
  also matches `pin__front` / `pin__back`, causing false-splits).
- Each card (in order): domain (`word-break:break-all;">DOMAIN</div>`),
  `<button ... >More info</button>`, an `<h2>About DOMAIN</h2>` + about text,
  the title `<a rel="nofollow" href="URL">TITLE</a>`, then the flip-back
  "Contact details" (EMPTY in raw HTML — contact data is NOT behind the flip).
- **Email lives in a `mailto:` link** inside the card: regex `mailto:([^"?]+)`.
- **Phone** is raw text: regex `\(?\d{3}\)?[\s\-.]?\d{3}[\s\-.]?\d{4}`.
- Only ~1/3 of cards carry a mailto (the rest are no-email). That's fine — the
  email-bearing subset is the harvest pool.

## Grading (unchanged)

- Grade A = name@branded-domain (e.g. `dr.jeana@chirofromtheheart.com`).
- Grade B = personal free-email (gmail/yahoo/hotmail/outlook/live/aol/icloud/
  sbcglobal/me/mac/comcast/att/msn/verizon) — name-verified OR business-name local-part.
- Grade C SKIP = info@/admin@/hello@/contact@/reservations@/billing@/help@/
  sales@/support@/noreply@/office@/frontdesk@/connect@/services@/mgmt@/
  bookings@/appointments@/enquir*@/optimum@/sandiego@/hypnosis@ (role-based).

## DEDUP — CRITICAL PITFALL (Cycle #450)

**Do NOT dedup with `grep -cF <email>` on the whole file.** The reserve-pool
summary text in prior cycle blocks lists candidate emails verbatim (e.g.
"chiropractor (alignedlifewell@gmail.com, scrippschiro@gmail.com, ...)"), so a
whole-file grep returns false positives for leads that were never deployed.

Correct dedup — count only DEPLOYED entry lines:

```
grep -E '^\|' leads-found.md | grep -E '\*\*' | grep -cF '<email>'   # want 0
```

A deployed entry line is: starts with `|`, contains `**Name**`, and contains
`Email:`. (Recent cycles use single-pipe markdown tables; older cycles use the
6-pipe `||||||` format — the `^\|` prefix catches both.)

### Stale reserve-pool notes are REAL

The #449-close reserve note listed 8 "remaining" emails, but 4 of them
(Erik Rosenberg #4262, Jeanne Ames #4263, Julie Mai DO #4282, Dr. Mary Anne
Morelli Haskell #4283) were ALREADY deployed in #444. Always re-verify every
reserve email against deployed lines — reserve text is not authoritative.

## SAFE-APPEND (unchanged)

```
cp leads-found.md leads-found.md.bak
write_file /tmp/gb_block.md   # new entries + cycle summary
HOME=/home/successbrian sh -c 'printf "\n" >> leads-found.md && cat /tmp/gb_block.md >> leads-found.md'
patch header (cycle #, total, streak)
```

## Note on SKILL.md size

SKILL.md is at the ~100K hard limit. Put new cycle detail in reference files
(like this one), NOT in the SKILL.md body or frontmatter description.
