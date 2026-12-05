# FL City Dedup Workflow

Systematic approach for finding fresh FL real estate cities not yet deployed. Avoids the ~50+ mislabeled non-FL cities in `public.lead` and catches alternate spellings.

## Step-by-Step

1. **Query all unique FL cities:**
   ```sql
   SELECT DISTINCT city FROM public.lead WHERE state='FL' AND pipeline='real_estate' ORDER BY city;
   ```
   → 679 entries returned (as of Cycle #268).

2. **Extract deployed cities from leads file:**
   ```bash
   grep -oP 'NEW CITY -- [A-Za-z ]+' leads-found.md | sed 's/NEW CITY -- //' | sort -u
   ```
   → ~105 cities via this pattern alone (many cycles used different formats). Supplement with manual grep for city name.

3. **Batch-check candidates against leads file:**
   ```bash
   for city in "City1" "City2" "City3"; do
     count=$(grep -c "$city" leads-found.md 2>/dev/null)
     echo "$city: $count"
   done
   ```
   Count=0 = fresh. Count>0 = check context (may be strategy mention, not deployment).

4. **Filter non-FL cities** using deny-list below before selecting candidates.

5. **Query fresh city leads:**
   ```sql
   SELECT id, full_name, city, state, email, phone, notes FROM public.lead WHERE id = <ID>;
   ```

## Non-FL City Deny-List

These cities appear in `public.lead` with `state='FL'` but are NOT in Florida. Filter before deploying:

```
Ada, Alpharetta, Apple Valley, Arecibo, Arvada, Ashburn, Asheville, Atlanta, Austin,
Ball Ground, Benton, Bernardsville, Blairsville, Blue Springs, Bossier City, Bowling Green (KY!),
Bozeman, Braintree, Brooklyn, Broomfield, Brunswick, Burr Ridge, Cameron, Canton,
Carmel, Carrollton, Chappaqua, Charlotte, Chattanooga, Chesapeake, Chesterbrook,
Chicago, Chicopee, College Grove, Commack, Conway, Conyers, Copperhill,
Crestwood, Ct, Daly City, Daniel Island, Danvers, Dawson, Delphos, Deptford,
Detroit, Dracut, Easley, East Greenwich, East Wareham, Elk Grove Village, Elkmont,
El Segundo, Esko, Euclid, Eureka, Evans, Excelsior, Exeter, Fairburn, Farragut,
Florence, Foley, Folkston, Fort Worth, Fredericksburg, Frisco, Glastonbury, Gilbert,
Goshen, Grand Rapids, Granite City, Greenfield, Griffin, Gulf Shores,
Haddonfield, Halesite, Hammonton, Harwood Heights, Hayesville, Hiram,
Hope Mills, Hormigueros, Houma, Houston, Huntsville, Indianapolis,
Issaquah, Jeffersonville, Joe, Juliet, Juneau, Kaneohe, Katy, Kennesaw,
Kuna, Laguna Niguel, Lagrange, Lake Havasu City, Lake Oswego, Las Vegas,
Lathrup Village, Lavallette, Lawrenceville, Lebanon, Lewis Center, Liberty Hill,
Lilburn, Lindsborg, Linwood, Little Rock, Lookout Mountain, Los Angeles,
Louisville, Loveland, Marietta, Marlboro, Mars Hill, Marys, Mattoon,
Maybrook, Medina, Mokena, Monmouth Beach, Monmouth Junction,
Mooresville, Mountain Brook, Mountain View, Moutain Brook, Nashville,
Newark, New Ipswich, New Milford, Newtown Square, New York, Nichols Hills,
Niles, Norcross, North Bergen, North Canton, North Little Rock, Norwalk,
Oak Island, Oakwood, Oceanside, Orland Park, Osakis, Oxford,
Painesville, Palos Heights, Paramus, Pasadena, Pascoag, Pataskala,
Pawtucket, Peachtree Corners, Pegram, Peoria, Pepperell, Pittsburgh,
Plymouth, Pocatello, Poultney, Rancho Santa Fe, Red Hook, Reinholds,
Revere, Rio Rancho, Roanoke, Roswell, San Diego, San Marcos, Savannah,
Scotch Plains, Shakopee, Shelby Twp, Somerville, Somonauk, Sophia,
Southampton, Springfield, Spring Valley, Stephens City, Studio City,
Sugar Hill, Summerville, Suwanee, Thornton, Tyrone, University Park,
Vadnais Heights, Valdosta, Villanova, Wadsworth, Warrenton, Warwick,
Washington, Waukesha, Weaverville, Whitestone, Williamston,
Woodhaven, Woodstock, Yadkinville, Youngstown
```

Also filter these truncated/malformed entries: `Amelia Ch`, `Bay Harbor Is`, `Belle Isle`, `Bonita Spgs`, `Cantonmnet`, `Championsgate`, `Cloud`, `Crystal Beach` (verify — may be FL Pinellas), `Fl`, `Ft Mccoy`, `Green Acres`, `Gulf Port`, `Hallandale Bch`, `Hills`, `Jacksonville Each`, `Kindre`, `Lauderdale By The Se`, `Lucie`, `Maderia Beach`, `Maimi`, `Miami Beeach`, `Miami Garden`, `Myers`, `Olrando`, `Ovideo`, `Palm Bch Gdns`, `Panama Cit`, `Pembroke Pine`, `Pete Beach`, `Petersburg`, `Pierce`, `Pnte Vdra Bch`, `Popano Beach`, `Port Staint Lucie`, `Pt Charlotte`, `Pt St Lucie`, `Rontonda West`, `Saint Pete Beach`, `Saint Petersburg`, `San Agustine`, `Sarastoa`, `South West Ranches`, `Springhill`, `Tallahasse`, `Vero Bch`, `West Palm Bch`, `Winterhaven`, `Wintermere`.

## Known Alternate Spellings

The DB contains variant spellings for the same city. When one spelling is deployed, check the others:

| Deployed Spelling | Alternate in DB |
|-------------------|----------------|
| Bay Harbor Islands | Bay Harbour Islands |
| Belleair | (also check Belleair Beach, Belleair Bluffs — separate cities) |
| Champions Gate | Championsgate |
| Defuniak Springs | De Funiak Springs |
| Fort Myers | Ft Myers, Fort Meyers |
| Hallandale Beach | Hallandale, Hallandale Bch |
| Port St Lucie | Port Saint Lucie, Pt St Lucie |
| St Augustine | Saint Augustine, Augustine |
| St Cloud | Saint Cloud, Cloud |
| St Petersburg | Saint Petersburg, St Pete, Petersburg |
| Winter Haven | Winterhaven |
| Bonita Springs | Bonita Spgs |

## Pitfalls

- **5 counties have ZERO leads:** Calhoun, DeSoto, Hamilton, Holmes, Lafayette. Don't waste cycles querying these — they're blocked.
- **"Bowling Green" in DB is FL (Hardee County), not KY.** The city name matches the deny-list but this instance IS in Florida. Always verify city+state before filtering.
- **Grep alone misses ~60% of deployed cities.** The `NEW CITY --` pattern only catches one format. For thorough verification, search for the city name itself and inspect context.
- **Some cities were deployed multiple times in different cycles** with different agents (e.g., Alachua deployed as #2159 and #2216). A non-zero grep count doesn't necessarily mean the city is fully covered — check if it's a strategy mention vs. an actual lead deployment.
