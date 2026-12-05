# Episcopal Diocese Staff Directory Pattern
**Discovered:** Cycle 83 (Jul 11, 2026) — Chicago Scout  
**Source:** `episcopalchicago.org/staff/`  
**Yield:** 11 staff emails in a single pass

## Why This Works
Diocesan/denominational regional offices differ from individual church sites:
- Use **simpler CMS** (WordPress with staff directory plugins, not JS-heavy megachurch platforms)
- List **all HQ staff** (not just pastors) — canon for networking, director of finance, treasurer, communications manager
- HTML is **clean and static** — `mailto:` links inside `<span class="staff-email">` with names in adjacent `<span class="staff-name">` or preceding `<h3>` elements
- No JavaScript rendering required

## Extraction Technique
Use the cron-mode-safe curl+parse chain (see `chicago-scout-cycle` Pitfall #27):
1. `curl -sL -A "Mozilla/5.0" --max-time 20 "https://diocese.org/staff/" -o /tmp/page.html`
2. Write Python parse script to disk (uses `re.findall` on mailto links + context extraction)
3. `python3 /tmp/parse.py` to extract email+name pairs
4. Write INSERT script with schema-aware per-database INSERTs
5. `python3 /tmp/insert.py`

## Email-to-Name Pairing
The staff page at `episcopalchicago.org/staff/` uses this pattern:
```html
<div class="staff-block">
  <h3>Andrea Mysen</h3>
  <!-- or: <span class="staff-name">Andrea Mysen</span> -->
  <span class="staff-title">Canon to the Ordinary and Chief of Staff</span>
  <span class="staff-email"><a href="mailto:amysen@episcopalchicago.org">Email</a></span>
  <span class="staff-phone">312.751.4203</span>
</div>
```

**Parse pattern:** Walk backward from each `mailto:` link to find the nearest preceding name element. Filter out role/department text by rejecting strings containing: `director`, `manager`, `assistant`, `canon`, `finance`, `property`, `treasurer`, `archdeacon`, `executive`.

## Known Yielding Pairs (Proven)
| Name | Email | Title |
|------|-------|-------|
| Andrea Mysen | amysen@episcopalchicago.org | Canon to the Ordinary and Chief of Staff |
| Crystal Plummer | cplummer@episcopalchicago.org | Canon for Networking |
| T.J. Houlihan | tjhoulihan@episcopalchicago.org | Canon for Development |
| Karin Gutierrez | kgutierrez@episcopalchicago.org | Exec Asst to Bishop |
| Luis Garcia | lfgarcia@episcopalchicago.org | Director Multicultural Ministries |
| Mike Choquette | mchoquette@episcopalchicago.org | Archdeacon |
| Rebecca Elfring-Roberts | rroberts@episcopalchicago.org | Director of Finance |
| Graicey Van Spankeren | gvanspankeren@episcopalchicago.org | HR and Finance Associate |
| Tom Camell | tcamell@episcopalchicago.org | Director Property Management |
| Jennifer Boyle-Tucker | jbtucker@episcopalchicago.org | Communications/Media |
| Keith Kampert | kkampert@episcopalchicago.org | Treasurer |

## Search Pattern for Future Cycles
- `site:*.org/staff/ diocese [city]`
- `[denomination] diocese [city] staff directory`
- `site:episcopalchicago.org/staff/`
- `site:*.org/about/staff/`

## Databases Inserted To
- `ecosystem_central.lead_scraper.oliabo_leads` — ✅ 11 inserted at quality_score=70
- `people_unified.lead_scraper.oliabo_leads` — ❌ Schema mismatch (no `quality_score`, no `metadata`, non-SERIAL `id` — see `chicago-scout-cycle` Pitfall #24 for details)
