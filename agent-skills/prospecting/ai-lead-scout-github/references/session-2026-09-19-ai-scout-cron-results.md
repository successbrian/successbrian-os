# Sep 19 2026 — AI Scout Cron Session Results

**DB state:** 26,258 → 26,267 ai-scout records (+9 net new)
**HN→GitHub matching:** 0% confirmed (77 HN authors checked, 0 GitHub bios with emails)
**Platforms checked:** Reddit ❌ 403, Twitter ❌ 401, YouTube ❌ JS-walled, Quora ❌ empty

## Method
1. HN Algolia REST API: 4 queries → 77 unique Show HN AI authors (30-day window)
2. GitHub profile check for each HN author: 0 emails found in bios
3. GitHub topic-based commit search: 8 queries → 4 emails (1 new after dedup)
4. Repo cloning (microsoft/DeepSpeed, langchain-ai/langchain, ggerganov/llama.cpp): 49 unique authors → 5 new inserts after quality filter + dedup

## New Inserts (9)
| Name | Email | Source | Quality |
|------|-------|--------|---------|
| Aliaksandr Darashevich | doroshevichag@gmail.com | HN Show HN (60pts) + GitHub | High |
| Han Yu | helloyu0903@gmail.com | DeepSpeed commits | Good |
| Abir Deol | abir.deol2006@gmail.com | llama.cpp commits | Good |
| Aman Karki | amankarki151@gmail.com | llama.cpp commits | Good |
| Benjamin Babik | ben@curlyben.com | llama.cpp commits | Good |
| Daniel Varga | vargad88@gmail.com | llama.cpp commits | Good |
| Randy Flood | randy.flood@ioactive.com | GitHub topic search | Medium |
| Alasdair Allan | alasdair@babilim.co.uk | GitHub topic search | Good |
| Loi Nguyen | loi.n_gds_ace@scientecpeople.com | GitHub topic search | Medium (corp) |

## Key Findings
- 3 AI repos (DeepSpeed, langchain, llama.cpp) cloned — most authors already in DB from Sep 19 repo sweep (6,663 from 5 different repos)
- GitHub API rate limited (403) after 2 topic queries — 30s+ wait needed
- HN Algolia REST API: LIVE, no auth needed, 77 authors from 30-day window
- DB saturation at 26,267: expect >90% dup rate on repeated cycles

## Bugs Fixed This Session
1. **"mail" substring trap:** `"mail" in "gmail.com"` → True. Never use substring matching for domain rejection.
2. **Python parameter order:** `is_valid(name, email)` vs `is_valid(email, name)` — function signature must match call order.
3. **re.match vs pattern.match:** `re.match(pattern, string)` not `pattern.match(string)` for string-pattern pairs.