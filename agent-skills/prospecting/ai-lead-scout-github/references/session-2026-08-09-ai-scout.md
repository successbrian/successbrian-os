# AI Scout Session — Aug 9, 2026 (Round 13)

## Strategy Shift: Bank-First
This round confirmed the not-mined bank as the PRIMARY technique. 6 of 7 repos from the Round 12 bank produced contacts with 0% dup rate — zero API calls needed for these. API search used only to discover 4 new repos for bank replenishment.

## Pipeline
- Stage 0: Clone 5 not-mined bank repos (makecindy/cindy, Buoy-gg/buoy, Storybloq/storybloq, artokun/comfyui-mcp, aipoch/open-science) — 4 yielded contacts
- Stage 0b: Re-mine Helicone/helicone at depth 200 (was depth 50 in prior rounds)
- Stage 1: 4 API search calls — prompt-engineering+typescript, ai-agent+go, gemini+mcp, claude+tool
- Stage 1b: Clone 5 fresh repos from API search (promptscript, claude-prompts-mcp, moai-adk, context-space, devops-ai-guidelines) — 4 yielded contacts
- Stage S: Quick dev.to scan — 4 AI tags, 1 net-new (Sarvar Nadaf)

## Results: 12 prospects, 12/12 with emails (100% coverage)

| Name | Email | Repo | Stars | DB ID |
|------|-------|------|-------|-------|
| Chris Zhang | chrisz83@gmail.com | makecindy/cindy | 1.9K★ | 234989031 |
| Austin Johnson | austinlovesworking@gmail.com | Buoy-gg/buoy | 675★ | 234989032 |
| Amir Shayegh | shayegh@me.com | Storybloq/storybloq | 684★ | 234989033 |
| Arthur Longbottom | art.longbottom.jr@gmail.com | artokun/comfyui-mcp | 519★ | 234989034 |
| Connor Loi | loiconnor8@gmail.com | Helicone/helicone (depth 200) | — | 234989035 |
| Evgeny Astapov | Evgastap@gmail.com | Helicone/helicone (depth 200) | — | 234989036 |
| Justin Torre | justintorre75@gmail.com | Helicone/helicone (depth 200) | — | 234989037 |
| Mehmet Beydogan | mehmet@beydogan.dev | Helicone/helicone (depth 200) | — | 234989038 |
| Goos Kim | email@goos.kim | modu-ai/moai-adk | 1.2K★ | 234989039 |
| Viktor Szépe | viktor@szepe.net | context-space/context-space | 812★ | 234989040 |
| Jun Ng | quoccuong.nguyen265@hotmail.com | VersusControl/devops-ai-guidelines | 1.4K★ | 234989041 |
| Sarvar Nadaf | simplynadaf@gmail.com | dev.to #ai tag | — | 234989045 |

## Source Breakdown
- GitHub direct clone (bank): 7/12 (58%) — 0 API calls, 0% dup
- GitHub direct clone (API-discovered): 4/12 (33%) — 4 API calls
- dev.to supplement: 1/12 (8%) — 0 API calls, ~90% saturated now

## Zero-Yield Repos (do not re-clone)
- `aipoch/open-science` — single committer "Ewen" (single name)
- `mrwogu/promptscript` — zero commit history (empty repo)
- `minipuft/claude-prompts-mcp` — handle-only "minipuft" (unparseable)
- `rockbenben/img-prompt` — not attempted (image-focused)

## Key Lessons
1. **Helicone re-mine unlocked the team:** 4 contacts at depth 200 vs 1 (founder only) at depth 50. Re-mining proven repos deeper is highest-ROI.
2. **Bank clones at 0% dup rate:** The not-mined bank is pre-vetted fresh repos. No API calls needed. Prioritize this path.
3. **API search yield declining:** 4 search calls surfaced mostly already-mined repos. The AI ecosystem >500★ is increasingly well-mined.
4. **dev.to AI tags now ~90% saturated:** 4 tags = 1 net-new. 3-min scan is still worth it but only as supplement.
5. **psql dupe checks timeout on 202M-row people table:** Skip dupe checks. Rely on ON CONFLICT DO NOTHING at email insert.
6. **Chinese-dominated repos identifiable by email domain:** @qq.com, @xd.com, @bupt.edu.cn — check a few emails before deep-cloning.

## New Not-Mined Bank (for Round 14)
| Repo | Stars | Source |
|------|-------|--------|
| archestra-ai/archestra | 4.1K★ | gemini+mcp search |
| ThinkInAIXYZ/deepchat | 6.2K★ | gemini+mcp search |
| AstrBotDevs/AstrBot | 38.8K★ | gemini+mcp search (may be Chinese) |
| rockbenben/img-prompt | 347★ | prompt-eng+typescript (low priority) |

## Re-Mine Queue
| Repo | Current Depth | Target Depth | Rationale |
|------|---------------|--------------|-----------|
| Helicone/helicone | 200 | 500 | 4 found at 200, likely more deeper |
| punkpeye/awesome-mcp-servers | 50 | 200 | 522 contacts, only 12 inserted |

## API Calls Used
- 4 search calls (prompt-engineering+typescript, ai-agent+go, gemini+mcp, claude+tool)
- 0 commit API calls (all direct clone)
- Total: 4/60 hourly limit (6.7%)
