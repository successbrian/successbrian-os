# AI Scout — Sep 20 2026 Session Reference

**Trigger:** User asked to search Reddit, Twitter, YouTube, Quora for AI-interested people (ChatGPT, Claude, Gemini, prompt engineering) with names + emails.

## Platform Status (Confirmed)
- Reddit: IP-level 403 — dead for individual prospecting
- Twitter/X: 401 no bearer token — dead
- YouTube: about pages JS-walled, Data API 0 leads — dead
- Quora: search backend returns nothing — dead
- HN Algolia story_text: empty for AI posts — dead for content, but REST API is LIVE for author discovery

## HN Algolia Queries That Worked (REST API only, NOT web_search)

| Query | Result | Notes |
|-------|--------|-------|
| `show hn chatgpt` | Most results | Broadest — many ChatGPT tool clones |
| `show hn claude ai` | Narrow | Claude-specific |
| `show hn gemini` | Strong | Gemini-focused — keepemovin (3346 pts), dvrp (488 pts), sohamrj (438 pts) |
| `show hn AI assistant` | Working | Additional AI assistant tools |
| `show hn prompt engineering` | Niche | Very small but relevant |

**Key finding:** HN Algolia REST API returns fresh Show HN AI stories with author usernames. Found 36 unique authors from 5 queries.

## GitHub Commit Search — Critical Limitation (Sep 20+)
`q=user:{hn_handle}+language:python` returns HTTP 422 for ALL HN usernames (tested 6/6: m24927605, altras, andrexibiza, cweichen, vincentping, 694623326). HN handles are short opaque strings that don't match code terms, so the API rejects them. **Do NOT retry 422s on HN usernames.**

## Repo Sweep Results (Validated Method)
Cloned `ggerganov/llama.cpp` and `lm-sys/FastChat` with `git clone --filter=blob:none --no-checkout`, extracted `git log --all --no-merges --format='%an|%ae' | sort -u`, filtered for personal email domains.

**llama.cpp:** 19 valid personal emails → 7 qualified leads inserted:
- Alexey Kopytko — alexey@kopytko.com
- Abetlen — abetlen@gmail.com
- Georgi Gerganov — ggerganov@gmail.com
- Roger Vroger — roger@vroger.com
- Faichou Zh — faichou.zh@gmail.com
- Vargad88 — vargad88@gmail.com (name quality lower)
- Iamfobey — iamfobey@gmail.com (name quality lower)

**FastChat:** 3 leads already in DB with `no_contact_found` status (emails now confirmed):
- Adam Sadovsky — asadovsky@gmail.com
- Aditya Mittal — adityamittal307@gmail.com
- Lisa Dunlap — lisabdunlap@gmail.com

**DB state:** 26,306 ai-scout people, 24,718 ai-scout emails (+7 people, +7 emails this session)

## Quality Filters Applied
- Rejected `.local`, `@users.noreply`, `@contributors`, corporate domains (amazon, google, microsoft, samsung, sony, ibm, oracle, gitlab, azure)
- Kept personal domains (gmail, outlook, proton, 163, edu)
- Flagged GitHub-handle-style names (Vargad88, Iamfobey) as lower quality

## Key Lesson
When HN→GitHub is 0% and DB is saturated (>15K), the **Full-Contributor Repo Sweep** on proven AI repos (llama.cpp, FastChat, whisper, EVA, InternVL) is the primary source. Topic-based GitHub commit search alone yields 3 leads from 8 queries — not sufficient.

## See Also
- `references/session-2026-09-19-ai-scout-repo-sweep.md` — Sep 19 repo sweep results
- `references/ai-scout-hn-queries-sep18.md` — Sep 18 HN query log
