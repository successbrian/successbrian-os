# Cycle #449 — CA Rotation + intently.co Category-Name Fix

## Deployment (10 leads, #4312-#4321, 5 Grade A + 5 Grade B)

- LA dietician tail (Anaheim): Deborah McCarthy/Nutrition4OC, Linda RD (linda-rd.com), MD Maximum Weight Loss — all Grade B (business-name personal emails).
- San Jose re-scrape: Alexandra Bley (Hypnosis for Wellbeing, Grade A), Broberg PT (Grade B), Alina Radinsky (Grade B).
- San Diego rotation: Aimee (Vibrance Nutrition, Grade A), Francesca (Healthful Living SD, Grade A), Brian (Strong Made Simple, Grade A), Elena (Russian Personal Trainer, Grade A).

## KEY FIX — intently.co category URL names (wasted-scrape prevention)

The city/category page is `https://intently.co/suppliers/United+States/{City}/{Category}`. Some "obvious" category names are WRONG and silently redirect to the homepage (265,968-byte index, ~20 junk cards) instead of 404-ing:

| WRONG (redirects to homepage) | CORRECT (returns real cards) |
|-------------------------------|------------------------------|
| `/Massage` | `/Massage+Therapy` |
| `/Acupuncture` | `/Acupuncture+Services` |
| `/Pilates` | (no San Jose pilates page — thin/absent) |
| `/Reflexology` | (no page — thin/absent) |
| `/Sports+Massage` | (no page — thin/absent) |
| `/Nutritionist` | `/Dietician` |

**Detection:** a valid category page is ~30-130 KB with a category-specific card count; the homepage index is exactly 265,968 bytes. If `curl` returns size=265968, the category name is wrong and you got the index.

## Card parsing (unchanged)

- Split raw HTML on `<div class="pin effect__click"` (NOT `class="pin"` — pin__front/pin__back false-split).
- `pin__front` has the website domain (`word-break:break-all`), the "About <domain>" blurb (contains the person's name), and the visible_link business name.
- `pin__back` has "Contact details" = email + phone (may be empty).
- Grade A = name@branded-domain (local-part is a real first/full name, same domain as the listing). Grade B = name@personal (gmail/yahoo/sbcglobal/mac) or business-name personal. Grade C SKIP = info@/admin@/hello@/contact@/etc.

## CA source state after #449 (for #450 targeting)

- **DRAINED (already deployed):** SD hypnotherapist (3: Bull/Osetek/Wendy Hill #445), SD ayurveda (Elisabeth/Surya #445), SD dietitian Grade A (Carmichael #444, Aimee/Francesca #449), SD personal trainer Grade A (Adrian #444, Brian/Elena #449), San Jose chiro/osteo/PT/hypnotherapist (#444/#448).
- **REMAINING Grade B (next cycle targets):** SD chiropractor (alignedlifewell@gmail.com, scrippschiro@gmail.com, erikrosenbergchiro@yahoo.com, jeanneames@sbcglobal.net), SD osteopath (Dr. Julie Mai, drmai.solanabeach@gmail.com), SD Ayurveda (Eric Isen, emisen@mac.com), SD personal trainer (sdptstudio@gmail.com, concentricfithealth@gmail.com, masterpiecefitness@live.com), SD physio/reflexology (1sdmassage@gmail.com), San Jose (cruzvc@yahoo.com Downtown Yoga Shala, david_puremt@yahoo.com Pure Massage, atharvayur28@gmail.com, jrgiove@gmail.com).
- **UNOPENED:** Los Angeles dietician (5 cards), LA other categories.
- **DEDUP GOTCHA this cycle:** meredith@mohypnosis.com, samanthabull@parentyourmind.com, elisabeth@suryawellnesssd.com all looked fresh in a Python `str.count()` cross-ref but were ALREADY deployed #445. **Always use `grep -cF email` (not Python `.count()`) for the authoritative dedup check** — the two disagreed this cycle (likely an encoding/normalization issue). Also check last-name variants for people deployed under a DIFFERENT email (e.g. Wendy Hill deployed as wendy.hill@sbcglobal.net, so wendyhillphd@gmail.com is the SAME person — skip).
