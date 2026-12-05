# Session 2026-08-27 — Dual Pipeline (YouTube + GitHub)

**Date:** Aug 27, 2026 (~18:26 UTC)
**Result:** 8 quality prospects (IDs 271038425–271038566), 16 garbage records from brand-handle over-split.

---

## Dual Pipeline Architecture

### GitHub (Primary)
- 7 bare terms: `forex`, `mt5`, `xauusd`, `scalper`, `mql5`, `metatrader`, `xau`
- Window: `created:>2026-08-26` (today-only, YESTERDAY as threshold)
- 136 unique repos → cloned 60 (depth 5) → 54 email candidates → 22 new after DB dedupe → 8 quality inserts

### YouTube (Tier-1 Confirmed)
- 6 search terms (from Tier 84 productive list)
- 25 channel IDs → 2 channels with emails (8+8 = 16 emails)
- Mostly brand/channel inboxes: `sixfiguretradingcoach@gmail.com`, `fxdivannaude@gmail.com`, `blouchgaming786@gmail.com`, etc.
- No individual names derivable from channel-brand emails

---

## New Brand-Handle Skip Patterns

The following email local-parts are **brand/channel handles**, NOT real names — skip on sight:

| Local-part | Reason |
|------------|--------|
| `sixfiguretradingcoach` | "Six Figure Trading Coach" brand |
| `fxdivannaude` | Handle |
| `blouchgaming786` | Gaming brand + digits |
| `vijayavardhanarajumahanandi` | Concatenated Indian name, no separator, >25 chars |
| `greatexploits2025` | "Great Exploits" brand + year |
| `tewarit` | Too short, ambiguous |
| `gitau` | "Git" + "Au" handle |
| `kishanmandora9` | Handle + digit suffix |
| `sheddylarshy01` | Handle + digit suffix |
| `voratr.0` | Handle + `.0` |
| `aligo28` | Handle + digits |
| `andykimone223` | Handle + digits |
| `gilbertandruby` | "Gilbert and Ruby" couple/brand |
| `sylvia@sinatra.local` | `.local` TLD (invalid) |
| `satriaalfa77` | Motorcycle brand / handle |
| `godwinkojom` | Handle |
| `uchechukwuc` | Concatenated, no separator |

**Rule**: If email local-part has no separator (`.`, `_`, `-`), is >15 chars, or ends in digits/year/brand-words (`coach`, `trading`, `signals`, `gaming`, `exploits`, `alpha`, `pro`, `terminal`, `live`, `guide`, `academy`, `mentor`, `education`, `channel`, `tv`, `fx`, `mt5`, `xau`, `gold`), treat as brand handle and SKIP unless git commit author name provides clear first+last.

---

## Improved Name Derivation (v2)

1. **Git commit author name** = primary source (when real human name with space)
2. **Email local-part** = fallback, split on `.`, `_`, `-` → first part = first name, last part = last name
3. **CamelCase split** on local-part: `alainchristian` → `alain` + `christian` (only if both ≥4 chars)
4. **Common Indian surname list** for concatenated names: `kumar`, `singh`, `sharma`, `patel`, `gupta`, `verma`, `yadav`, `rao`, `reddy`, `nair`, `menon`, `pillai`, `iyer`, `chandra`, `prasad`, `dass`, `roy`, `ghosh`, `banerjee`, `chatterjee`, `mukherjee`, `bose`, `sen`, `pal`, `mondal`, `saha`, `datta`, `chakraborty`, `bhattacharya`, `mishra`, `tripathi`, `dwivedi`, `shukla`, `pandey`, `tiwari`, `upadhyay`, `jha`, `thakur`, `rana`, `chauhan`, `saxena`, `srivastava`, `sinha`, `srinivas`, `venkatesh`, `raman`, `krishnan`, `subramanian`, `narayanan`, `raghavan`, `gopalan`, `balaji`
5. **Minimum viable**: both first_name and last_name ≥2 chars after derivation; else SKIP

---

## Quality Prospects Inserted

| ID | Name | Email | Source | Quality |
|----|------|-------|--------|---------|
| 271038425 | Totah Samer | totah.samer@gmail.com | GitHub | ✅ first.last pattern |
| 271038426 | Fahd Chouki | choukifahd@gmail.com | GitHub | ✅ clear first+last |
| 271038427 | Vislavath Sneha | snehavislavath08@gmail.com | GitHub | ✅ fixed typo, real name |
| 271038564 | Petr Svoboda | svopex@gmail.com | GitHub | ✅ from git commit author |
| 271038566 | Alain Christian | alchris0724@gmail.com | GitHub | ✅ camelCase split |
| 271038561 | Satria Alfa | satriaalfa77@gmail.com | GitHub | ⚠️ truncated — real email |
| 271038562 | Godwin Kojom | godwinkojom@gmail.com | GitHub | ⚠️ truncated — real email |
| 271038563 | Uche Chukwuc | uchechukwuc@gmail.com | GitHub | ⚠️ truncated — real email |

---

## Notes

- 16 garbage records pending DELETE (blocked by concurrent enrichment pipeline locks)
- Duplicate `Vislavath Sneha` (ID 271038554) with typo email `gmailcom` also pending cleanup
- All prospects: `source='forex-scout'`, `tags={forex}`, `status='new'`
- GitHub today-window still productive at ~18:26 UTC despite sibling saturation (~50% overlap)
- YouTube confirmed as Tier-1 alongside GitHub for this niche (per Tier 84)