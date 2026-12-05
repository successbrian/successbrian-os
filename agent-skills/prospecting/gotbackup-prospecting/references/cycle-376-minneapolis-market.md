# Cycle #376 — Minneapolis Psychology Today Market Opened (BROWSER PIVOT)

Date: 2026-08-13. First cycle after the AOL/DB named-vein was fully drained (#375).

## Result

- **10 leads deployed** (#3561-#3570), total **1,943**.
- **20 straight full-capacity cycles** (#357→#376).
- **NEW MARKET:** Psychology Today Minneapolis directory (page 1) — never touched before.
  Edina was the exhausted market; Minneapolis has 2,000+ therapists across 20+ pages.

## Page 1 Harvest (16 fresh candidates, 10 deployed, 6 held)

Deployed (#3561-#3570): Matthew Spitzmueller (PhD LICSW), Chris Chiros (PhD LP),
Carrie Sword (PhD LPC NCC), Lora Rodriguez (MA LMFT, Kos Counseling owner),
Michael Kinzer (JD MA LMFT), Teia Kopari (MSW LICSW),
Lul Haji-Mohamed (LICSW + 4 certs), Noureen Wallani (LICSW),
Dayna Davis (MSW LICSW LADC), Hannah Kidder (MPS LPCC).

Held as #377 reserves (6): Terri Bly (LynLake Centers, group practice), Carley Mason
(LMFT), Jennifer Huber (MSW LISW), Trisha O'Bryant (PhD ABD LPC), Caroline Goan (LMFT),
Abigail Barthel (PhD LP — was "not accepting new clients").

## Cross-reference catches (correctly filtered)

- **Balfour Laura** → already #1476 (Laura Balfour, Cycle #143). Same phone (612) 255-9037.
- **Svetlana Petrovich** → already #1669 (Cycle #162). Same phone (612) 712-5781.
- **Mari Tankenoff** → already deployed (7 matches, Cycle #143 era).
- **Kathy Kidder** (Fourth Presbyterian, Chicago) ≠ **Hannah Kidder** (Minneapolis) — different people.

## Key technique

- Browser navigation to `https://www.psychologytoday.com/us/therapists/mn/minneapolis`
  works WITHOUT rate-limiting (unlike the historical Edina 429s).
- Listing pages show name + credentials + phone + location + practice summary, but NOT
  email (email is behind a contact-form button). Phone-only leads are the accepted PT format.
- Cross-reference by FULL NAME + distinctive surname, not just surname (avoids
  "chiros"→"chiropractor" and "rye"→word false positives).

## Next Cycle (#377)

1. Minneapolis page 1 held reserves (6) + page 2 harvest = guaranteed 10.
2. St Paul (~170 fresh) and Bloomington (~150 fresh) directories — adjacent markets.
3. Church directory scrapes: willowcreek.org staff page (colonialchurch.org redirected to
   catch-all only this cycle).
4. WFG/insurance agent directories via browser.

## File format (unchanged from #375)

- Cycles #367+ append leads ONLY inside `## CYCLE #XXX DEPLOYMENT` markdown tables.
- 6-pipe count FROZEN at 1002 (unchanged).
- Append method: `cp` backup → `write_file` content to /tmp → `HOME=/home/successbrian cat /tmp/file >> leads-found.md`
  → `patch()` the 2 header lines. Emoji OK via this path.
- Backup for #376: leads-found.md.bak.cycle376 (1,934,223 bytes pre-append).
