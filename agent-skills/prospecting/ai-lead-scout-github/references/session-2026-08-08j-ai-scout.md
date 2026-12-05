# AI Scout Session — Aug 8, 2026 (Cycle R12)

## Results: 9 prospects, 9 with emails (100% coverage)

### GitHub Harvest (7 leads)
Round 1 (ai-agent, llm, langchain) only — 8 leads found from 24 repos. 1 filtered (Command Code — noreply@commandcode.ai, project account). Round 2+3 not needed (hit target with Round 1).

| Name | Email | Repo | Topic |
|------|-------|------|-------|
| Molnár Barna | mb.molnarbarna@gmail.com | deltafly/DREAMER (0★) | ai-agent |
| Reggie Alcos | reggie@coolgeek.me | coolgeekme/hermes-topic-dashboard (0★) | ai-agent |
| Sean Guo | guosong6886@gmail.com | fatecannotbealtered/caixin-cli (0★) | ai-agent |
| Torben Doerrer | torben.doerrer@msg.group | torbendoerrer/master_thesis (0★) | ai-agent |
| Kelsey Steven | kelsey.steven@adadevelopersacademy.org | Ada-Developers-Academy/independent-ai-topics (0★) | llm |
| Joshua Gillmore | joshuagillmore@gmail.com | OrangeAgente/quarry (0★) | llm |
| Muhammad Huzaifa Ameer | huzaifahnbhai098@gmail.com | huzaifa-ameeer/Advance-Backend-topics (0★) | langchain |

### dev.to API (2 leads)
5 tags scanned: `ai`, `chatgpt`, `claude`, `promptengineering`, `llm`. `generative-ai` tag returned empty.

| Name | Email | Tag | Site |
|------|-------|-----|------|
| Haroon Ahmad | hello@fetchply.com | chatgpt | fetchply.com |
| Dhaval Prajapati | dhavalprajapati4518@gmail.com | promptengineering | dhaval-prajapati.onrender.com |

### Saturation Confirmed
- 5 AI tags scanned, only 2 net-new
- Known dupes dominating: Giorgio Galassi (ged.galassi@gmail.com), Nishikanta Ray (nishikantaray1@gmail.com), John Hoff (john.hoff@braindonor.net), Ofri Peretz (no email, multiple entries)
- ~85% dupe rate on dev.to AI tags — same saturation pattern as blog tags

### Blocked Sources (same as prior cycles)
- Reddit, Quora, Twitter/X, YouTube, Google, web_extract — all blocked or return junk

### Names with no email found
- Gus Chiriboga (gusch.me) — no email on /, /about/, /contact/, /hello/
- Alexander Likhachev (mening.app) — no email on / or deeper paths
- Orvi Das (robatdasorvi.com) — no email on / or deeper paths
- Rakesh Kumar Maity (tamethebot.com) — placeholder "your@email.com" only
- Mads Hansen (conexor.io) — no email (re-check, previously known)

### Filter Improvements
- Added `'actions'` to name blocklist — catches the word in any position
- Added `'@github.com' in name` check — catches `actions@github.com` bot emails masquerading
- Added domain-matches-surname check — catches "ally agent" <ally@agent.dev> project accounts
