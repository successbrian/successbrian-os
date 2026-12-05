# Session 2026-09-09: YouTube Channel Prospecting + HN Show HN Results

## YouTube Data API v3 Results

**Queries executed (4):**
- `prompt engineering AI creator`
- `ChatGPT Claude Gemini tutorial`
- `AI automation tutorial`
- `ChatGPT tips creator`

**Channels found:** 40 unique channels

**Email extraction results:**

### From Channel Descriptions (API `brandingSettings.channel.description` + `snippet.description`)
- Only 1 channel had email directly in description: **Prompt Engineering** → `engineerprompt@gmail.com` (already in DB)

### From Linked Website Crawling (Critical Finding)
| Channel | Website | Email Found | Status |
|---------|---------|-------------|--------|
| Prompt Engineering | engineerprompt.ai | engineerprompt@gmail.com | Already in DB |
| Maverick Maltin | mavgpt.ai | maverick@maltin.com | Already in DB |
| Matt Wolfe | futuretools.io | mattwolfe@smoothmedia.co | Already in DB |
| Kevin Stratvert | kevinstratvert.com | website@kevinstratvert.com | **NEW** |
| Ali (AI Automation Telugu) | atomiseai.com | atomiseaicontacts@gmail.com | **NEW** |
| Celia (SmartWorkAI) | smartworkai.com | (none) | No email |

**Key insight:** Channel descriptions rarely contain emails directly. **Linked personal websites are the primary email source** — 5 of 6 emails came from crawling the website URL in the channel description, not from the YouTube API response itself.

## New Prospects Inserted

```sql
-- Kevin Stratvert (former Microsoft PM, AI/tutorial creator)
INSERT ... VALUES ('Kevin', 'Stratvert', 'ai-scout', ARRAY['ai','youtube'], 'new', 'website@kevinstratvert.com', json_build_object('platform','youtube','channel','Kevin Stratvert','url','https://www.kevinstratvert.com'));

-- Ali Atomise (AI automation consultant, n8n/Claude Code tutorials)
INSERT ... VALUES ('Ali', 'Atomise', 'ai-scout', ARRAY['ai','youtube'], 'new', 'atomiseaicontacts@gmail.com', json_build_object('platform','youtube','channel','Ali | AI Automation Telugu','url','https://www.atomiseai.com'));
```

## HN Show HN Prospecting (Supplementary)

**Algolia API:** `https://hn.algolia.com/api/v1/search?query="Show HN" "AI" "email me at"&hitsPerPage=30`

- 29 unique emails extracted from story_text
- 28 already in DB
- 1 new (`zach@maxium.ai`) but no verifiable name via HN User API → not inserted
- Technique validated: HN User API `about` field extraction works for founder names

## Yield Comparison

| Method | Leads Examined | New Inserts | Dupe Rate |
|--------|---------------|-------------|-----------|
| YouTube API + website crawl | 6 | 2 | 67% |
| HN Algolia + User API | 29 | 0 | 100% (1 unverifiable) |
| **Total** | **35** | **2** | **~94%** |

## Recommendation

For future AI-scout cycles:
1. **Always crawl linked websites** from YouTube channel descriptions — not just API fields
2. **Use HN Algolia API** for Show HN founder prospecting (more reliable than web_search)
3. **Accept corporate emails from Show HN founders** — they explicitly invite contact
4. **xurl setup needed** for Twitter/X if that channel is to be tested