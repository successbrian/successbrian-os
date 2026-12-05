# Session 2026-09-10 — Podcast RSS Lead Gen

## Run Summary
- **Script**: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`
- **Source tag**: `general-scout:podcast-rss`
- **Run timestamp**: 2026-09-10T07:32:06.587740
- **Runtime**: ~5.5 minutes
- **Terms**: 62 verified-fresh deep-cut terms (zero collisions vs 2,262 used-term pool)
- **Podcasts checked**: 552
- **Feeds with email found**: 247
- **Unique personal emails**: 138
- **Business-name rows rejected**: 255
- **New leads INSERTED**: 75
- **Zero business-name leaks**: 0/75
- **All emails on personal domains**: gmail.com, yahoo.com

## Term Rotation
Rotated the TERMS list in `general_scout_podcast_scrape_0821.py` from the original ~70 exhausted niches to 62 fresh niches:

### Trades/crafts/solo-making (person-hosted)
- acoustic guitar repair, archery instructor, blacksmithing, bricklaying, ceramic glazing, copper smithing, antique watch repair, violin repair, organ repair, saxophone repair, drum repair, paddleboard building, rowboat building, furniture making, paper making, pottery wheel, metalsmithing, etching, linocut, printmaking, woodblock printing, watercolor painting, portrait drawing, sketching, illustration

### Building/restoration (solo makers)
- fresco painting, mural painting, stained glass making, mosaic making, rural living, self-reliance, handmade, artisan, woodcraft

### Photography/visual arts
- photography, astrophotography, wildlife photography, bird photography, darkroom photography, film making, documentary filmmaking, video editing, sound recording, audio engineering

### Music (solo artist/maker)
- music production, singer songwriter, jazz, classical music, opera, brass band, bluegrass, country music, folk music, gospel music

### Rural/lifestyle
- rancher, beekeeping, homesteading, farming, ranching, off-grid, apiculture, permaculture

## Verification
- **Fresh-term check**: AST-parsed the TERMS list from the target script, cross-checked against all other `general_scout*.py` scripts in both directories — 62/62 terms fresh, zero collisions
- **Runtime assertions**: `len(TERMS) >= 60` and `len(set(TERMS)) == len(TERMS)` both passed
- **Post-run DB verification**: 75 fresh inserts confirmed via `SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE source='general-scout:podcast-rss' AND created_at >= now() - interval '5 minutes'`
- **Quality check**: 75/75 rows have valid personal emails, 0 business-name leaks, 0 duplicate (full_name, email) pairs, 0 cross-join violations

## Key Files
- Script: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py`
- DB table: `ecosystem_central.lead_scraper.oliabo_leads`
- DB trigger: `lead_scraper.guard_oliabo_leads_insert()` (final authority on business-name guard + dedup)

## Used-Term Pool Status
- Total used terms across all scripts: 2,262+
- Fresh terms available: ~450+ viable niches remain untried
- Scanner pattern: scan both `/home/successbrian/scripts` and `/home/successbrian/.hermes/profiles/altair/scripts`, exclude the target script itself