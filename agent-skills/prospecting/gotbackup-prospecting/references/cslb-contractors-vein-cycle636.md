# cslb_contractors Vein — Filter Reconstruction (Cycle #636)

The `gotbackup-prospecting` reference files were pruned (only `db-connection-and-cycle279.md` remains). The BAD_CITIES blacklist and the "filter script" referenced throughout SKILL.md are GONE. This reference reconstructs the cslb_contractors extraction/filter so a future cycle does not re-derive it. cslb_contractors is the PRIMARY (sole) active vein with ~2,130 fresh name-matched personal-email contractors — enough for ~200 more cycles.

## 1. Data structure (`people_unified.people.people`, source='cslb_contractors')

- 21,994 rows. `state` is UNIFORMLY `'CA'` — **useless for validation** (do not filter on state).
- `city` carries **wrong-state contamination** from notary cross-referencing: Austin, Atlanta, Baltimore, Baton Rouge, Albuquerque, Ann Arbor, Aberdeen, Abilene, Addison, Akron, Alpharetta, Amherst, Apalachin, Argyle, Arlington, Athens, Aurora, Beaverton, Bedford, etc. These are the notary's city (from a name-match against other-state Socrata notary/STR lists), NOT the CA contractor's business city.
- `extra_data->>'notes'` format (single line, pipe-separated):
  `CSLB contractor principal | Business: <COMPANY> | License: <N> | Role: <ROLE> | Email from <SOURCE>.`
- `role` is itself a **pipe-separated compound**: `Sole Owner| Responsible Managing Officer/Chief Executive Officer/President`. `Continuance Granted` is a LICENSE STATUS, not a role — it can appear as the first segment; skip it and read the real role from later segments.

### Contamination markers (in notes)
- **REJECT** notes containing `NOLA STR crossref.` or `Orlando STR` (email matched a New Orleans / Orlando short-term-rental license holder — false-identity match). ~385 rows carry these markers.
- `Email from TX Notary Public Commissions (Socrata).` is the **STANDARD clean source** (acceptable).

## 2. CRITICAL: psql extraction must use CSV, not `-t -A`

`psql -t -A` defaults its field separator to `|` (NOT tab). Since `extra_data` JSON contains `|` characters inside `notes`, `-t -A` output corrupts the row into an unbounded number of `|`-split columns. A `.split("\t")` parser returns garbage (0 candidates).

**Use `COPY ... TO STDOUT WITH CSV`** and parse with Python `csv.reader`:

```python
import subprocess, csv, io
q = ("COPY (SELECT id, first_name, last_name, city, state, primary_email, extra_data "
     "FROM people.people WHERE source='cslb_contractors' "
     "AND primary_email IS NOT NULL AND primary_email != '') TO STDOUT WITH CSV;")
r = subprocess.run(["psql", "-d", "people_unified", "-t", "-A", "-c", q],
                   capture_output=True, text=True, timeout=300)
rows = list(csv.reader(io.StringIO(r.stdout)))
```

## 3. Filter pipeline (in order)

1. **Personal domain whitelist** (reject bank/gov/corporate domains — chase.com, wellsfargo.com, *.gov, statefarm.com, etc. are work emails from the notary crossref):
   - Webmail: gmail, yahoo, hotmail, outlook, live, aol, icloud, protonmail, pm.me, msn, me, ymail, mail.com, rocketmail.com
   - ISP: att.net, sbcglobal.net, comcast.net, cox.net, verizon.net, bellsouth.net, swbell.net, pacbell.net, earthlink.net, mindspring.com, netzero.net/.com, juno.com, peoplepc.com, prodigy.net, flash.net, cs.com, email.com, netscape.net, lycos.com, charter.net, suddenlink.net, frontier.com, centurylink.net, any `*.rr.com`
   - **Reject corrupted domains**: `@gmail.comu`, `@yahoo.comm`, `@*.netu` (trailing-letter corruption passes naive `@(gmail|yahoo)\.` regexes — verify the FULL domain).
   - NOTE: `status='dead_domain'` / `lead_score=0` is a FALSE flag on ISP/webmail (batch-verification artifact). Do NOT filter on it.
2. **Name-match local-part gate** — `norm()` = lowercase + strip all non-alpha (including digits):
   - local = `norm(email local-part)`, fn = `norm(first)`, ln = `norm(last)`
   - strength A: local == fn+ln OR ln+fn
   - strength B: local == fn[0]+ln OR fn+ln[0]
   - (e.g. `nathan.garcia722` → `nathangarcia` = A; `carlos.aguilar3` → `carlosaguilar` = A; `andersoneva2000` → `andersoneva` = last+first = A)
3. **Role tiers** (from notes `Role:` segment; check each pipe-separated sub-role):
   - Tier 1 (best): `Sole Owner`
   - Tier 2: `Chief Executive Officer` / `President` / `General Partner` / `Managing Member` / `LLC Manager` / `LLC Member`
   - **REJECT**: `Responsible Managing Employee` (explicitly an employee), bare `Officer`, `Responsible Managing Officer` alone (license qualifier, not clearly owner).
4. **City validation — 483-city WHITELIST** (replaces the lost BAD_CITIES blacklist; see section 4).
5. **Dedup** — against the leads file on BOTH email (lowercased) and normalized full name (`norm(first+" "+last)`), for all three deployed formats (`| NNNN |`, `|||||| NNNN |`, `|| NNNN |`). Then a final ground-truth `grep -cE '^\| [0-9]+ \| \*\*Full Name\*\*'` = 0 before append.

## 4. City whitelist — 483 incorporated CA municipalities

Source: Wikipedia "List of municipalities in California". Regenerate by `browser_navigate` to that page, then `browser_console` JS that grabs the first `<td>`/`<th>` of each row in the table whose headers include `Name`+`County`+`Type` (strip `†`/`‡` markers). Returns 483 names.

The whitelist approach is MORE robust than the old exact-match blacklist: it rejects ANY non-incorporated city (including all wrong-state leakage) at the cost of also rejecting legitimate CA CDPs/neighborhoods (Los Osos, Winnetka, Altadena, etc.) that earlier cycles deployed. With ~1,300 strength-A candidates this is a non-issue — prioritize safety. Ambiguous cross-state names (Ontario, Albany, Riverside, Richmond, Auburn, Anderson, Arcadia, Glendale, Newark, Orange, Lincoln, Jackson, Marina, Paradise, Plymouth, Williams, Winters) are ACCEPTED when they match a CA incorporated name, because the source is a CA contractor list and the contractor's real city is CA.

Full 483 list (copy into the filter as a `set`):

```
Adelanto Agoura Hills Alameda Albany Alhambra Aliso Viejo Alturas Amador City American Canyon Anaheim Anderson Angels Camp Antioch Apple Valley Arcadia Arcata Arroyo Grande Artesia Arvin Atascadero Atherton Atwater Auburn Avalon Avenal Azusa Bakersfield Baldwin Park Banning Barstow Beaumont Bell Bell Gardens Bellflower Belmont Belvedere Benicia Berkeley Beverly Hills Big Bear Lake Biggs Bishop Blue Lake Blythe Bradbury Brawley Brea Brentwood Brisbane Buellton Buena Park Burbank Burlingame Calabasas Calexico California City Calimesa Calipatria Calistoga Camarillo Campbell Canyon Lake Capitola Carlsbad Carmel-by-the-Sea Carpinteria Carson Cathedral City Ceres Cerritos Chico Chino Chino Hills Chowchilla Chula Vista Citrus Heights Claremont Clayton Clearlake Cloverdale Clovis Coachella Coalinga Colfax Colma Colton Colusa Commerce Compton Concord Corcoran Corning Corona Coronado Corte Madera Costa Mesa Cotati Covina Crescent City Cudahy Culver City Cupertino Cypress Daly City Dana Point Danville Davis Del Mar Del Rey Oaks Delano Desert Hot Springs Diamond Bar Dinuba Dixon Dorris Dos Palos Downey Duarte Dublin Dunsmuir East Palo Alto Eastvale El Cajon El Centro El Cerrito El Monte El Segundo Elk Grove Emeryville Encinitas Escalon Escondido Etna Eureka Exeter Fairfax Fairfield Farmersville Ferndale Fillmore Firebaugh Folsom Fontana Fort Bragg Fort Jones Fortuna Foster City Fountain Valley Fowler Fremont Fresno Fullerton Galt Garden Grove Gardena Gilroy Glendale Glendora Goleta Gonzales Grand Terrace Grass Valley Greenfield Gridley Grover Beach Guadalupe Gustine Half Moon Bay Hanford Hawaiian Gardens Hawthorne Hayward Healdsburg Hemet Hercules Hermosa Beach Hesperia Hidden Hills Highland Hillsborough Hollister Holtville Hughson Huntington Beach Huntington Park Huron Imperial Imperial Beach Indian Wells Indio City of Industry Inglewood Ione Irvine Irwindale Isleton Jackson Jurupa Valley Kerman King City Kingsburg La Cañada Flintridge La Habra La Habra Heights La Mesa La Mirada La Palma La Puente La Quinta La Verne Lafayette Laguna Beach Laguna Hills Laguna Niguel Laguna Woods Lake Elsinore Lake Forest Lakeport Lakewood Lancaster Larkspur Lathrop Lawndale Lemon Grove Lemoore Lincoln Lindsay Live Oak Livermore Livingston Lodi Loma Linda Lomita Lompoc Long Beach Loomis Los Alamitos Los Altos Los Altos Hills Los Angeles Los Banos Los Gatos Loyalton Lynwood Madera Malibu Mammoth Lakes Manhattan Beach Manteca Maricopa Marina Martinez Marysville Maywood McFarland Mendota Menifee Menlo Park Merced Mill Valley Millbrae Milpitas Mission Viejo Modesto Monrovia Montague Montclair Monte Sereno Montebello Monterey Monterey Park Moorpark Moraga Moreno Valley Morgan Hill Morro Bay Mount Shasta Mountain House Mountain View Murrieta Napa National City Needles Nevada City Newark Newman Newport Beach Norco Norwalk Novato Oakdale Oakland Oakley Oceanside Ojai Ontario Orange Orange Cove Orinda Orland Oroville Oxnard Pacific Grove Pacifica Palm Desert Palm Springs Palmdale Palo Alto Palos Verdes Estates Paradise Paramount Parlier Pasadena Paso Robles Patterson Perris Petaluma Pico Rivera Piedmont Pinole Pismo Beach Pittsburg Placentia Placerville Pleasant Hill Pleasanton Plymouth Point Arena Pomona Port Hueneme Porterville Portola Portola Valley Poway Rancho Cordova Rancho Cucamonga Rancho Mirage Rancho Palos Verdes Rancho Santa Margarita Red Bluff Redding Redlands Redondo Beach Redwood City Reedley Rialto Richmond Ridgecrest Rio Dell Rio Vista Ripon Riverbank Riverside Rocklin Rohnert Park Rolling Hills Rolling Hills Estates Rosemead Roseville Ross Sacramento St. Helena Salinas San Anselmo San Bernardino San Bruno San Carlos San Clemente San Diego San Dimas San Fernando San Francisco San Gabriel San Jacinto San Joaquin San Jose San Juan Bautista San Juan Capistrano San Leandro San Luis Obispo San Marcos San Marino San Mateo San Pablo San Rafael San Ramon Sand City Sanger Santa Ana Santa Barbara Santa Clara Santa Clarita Santa Cruz Santa Fe Springs Santa Maria Santa Monica Santa Paula Santa Rosa Santee Saratoga Sausalito Scotts Valley Seal Beach Seaside Sebastopol Selma Shafter Shasta Lake Sierra Madre Signal Hill Simi Valley Solana Beach Soledad Solvang Sonoma Sonora South El Monte South Gate South Lake Tahoe South Pasadena South San Francisco Stanton Stockton Suisun City Sunnyvale Susanville Sutter Creek Taft Tehachapi Tehama Temecula Temple City Thousand Oaks Tiburon Torrance Tracy Trinidad Truckee Tulare Tulelake Turlock Tustin Twentynine Palms Ukiah Union City Upland Vacaville Vallejo Ventura Vernon Victorville Villa Park Visalia Vista Walnut Walnut Creek Wasco Waterford Watsonville Weed West Covina West Hollywood West Sacramento Westlake Village Westminster Westmorland Wheatland Whittier Wildomar Williams Willits Willows Windsor Winters Woodlake Woodland Woodside Yorba Linda Yountville Yreka Yuba City Yucaipa Yucca Valley
```

## 5. Leads file — current structure (append-at-end)

The file is a series of **cycle blocks**, each = 10 lead rows + `### Category Breakdown` + `### Cycle Notes` + `### Source Status` + `### Reserve Pool Status` + `### Next Cycle Strategy` + `**Generated by Altair ... #NNN ...**`. The newest block is at the END. **Append the new block at the end** — the old reverse-scan-for-`||||||` insertion-point logic in SKILL.md is STALE for the current headerless format.

Deployed-entry formats coexist (dedup against ALL three):
- Headerless `| NNNN | **Name** | Profession | City, CA | ...` (current, ~3,584 rows)
- Legacy 6-pipe `|||||| NNNN | **Name** |` (~1,018 rows)
- Legacy 2-pipe `|| NNNN | **Name** |` (~50 rows)

Safe append: (1) `cp leads-found.md leads-found.md.bak.cycleNNN`; (2) `write_file` the new block to `/tmp/gb_cycleNNN.md` (unicode/emoji fine); (3) `cat /tmp/gb_cycleNNN.md >> leads-found.md`; (4) `patch` the two header lines. Never `write_file` the leads file directly (overwrite risk).

## 6. Header "total leads" discrepancy (pre-existing, leave as-is)

The header count runs ~40 UNDER the actual deployed-row sum (header tracks 1-pipe + 6-pipe; there are 50 legacy 2-pipe entries + a 10-entry offset never folded in). Do NOT "fix" it — increment by exactly +10 per cycle to preserve the clean +10/cycle signal. Note it in the report if asked, but don't reconcile mid-cycle.
