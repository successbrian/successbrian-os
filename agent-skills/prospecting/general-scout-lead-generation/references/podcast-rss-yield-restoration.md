# Podcast RSS Yield Restoration via Ultra-Niche Rotation (Sep 16 2026)

## Signal: Source Exhaustion
When podcast RSS yields 0 new inserts despite unique emails found, the niche bucket is exhausted.
Rotate to a completely different category bucket.

## Verified Working: Ultra-Niche Solo-Maker/Hobby Rotation (5 niches → 13 leads)
These niches were NEVER used before Sep 16 2026 and yielded 13 net-new leads:

| Term | Source | Email |
|------|--------|-------|
| lockpicker locksport podcast | The Lock Sportscast | charles@charlesbuildscrap.com |
| aquascaping planted tank podcast | The Aquarium Guys | aquariumguyspodcast@gmail.com |
| cartridge reloading podcast | Cartridge Reloading | gettrained2day@gmail.com |
| mycology mushroom foraging podcast | Year of Plenty | theyearofplenty@gmail.com |
| clock repair horology podcast | Antique Auction Forum | auctionpodcast@me.com |

## Configuration for Fresh Runs
- `RESULT_LIMIT = 5` (per iTunes search)
- `SEARCH_DELAY = 0.5s`
- `FEED_DELAY = 0.3s`
- `FEED_TIMEOUT = 15s`
- Run 5-10 fresh niches per batch to stay within timeout windows

## Known Show-Title/Brand Name Leaks in This Batch
These inserted rows have show/brand titles as `full_name` instead of person names — flag for review:
- `The Aquarium Guys` → aquariumguyspodcast@gmail.com
- `Art Astra Podcast` → artastrapodcast@gmail.com
- `The Aquarist Podcast` → plecoparadisellc@gmail.com
- `The Lock Sportscast` → charles@charlesbuildscrap.com
- `The Deep End with Eric Triplett` → brian@contractorlifeacademy.com
- `Cartridge Reloading - What's the deal?` → gettrained2day@gmail.com
- `Sportsmen's Empire - Whitetail Hunting` → knightsoftheapex@gmail.com
- `Antique Auction Forum` → auctionpodcast@me.com
- `MADE WITH THESE HANDS` → alix.costin.illustration.glass@gmail.com
- `Unladylike` → sponsors@multitude.productions (ROLE EMAIL - was NOT filtered)

**Pitfall**: The script's `_valid_email()` does NOT block `sponsors@` as a role prefix.
Add `sponsors` to SKIP_PREFIXES if role-email leakage is a concern.

## Business-Name Guard False Negatives
The business-name guard (`BUSINESS_NAME_RE`) catches LLC/INC/CORP/BAR/EDUCATION etc. but
does NOT catch show-title patterns like "The X Podcast", "Y Forum", "Z Show".
Consider adding a person-name heuristic (`_is_person_name()`) alongside the keyword guard.
