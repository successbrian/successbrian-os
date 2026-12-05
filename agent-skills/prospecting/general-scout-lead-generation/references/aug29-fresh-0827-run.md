# Fresh 0827 Podcast RSS Run — Partial Results (Aug 29 2026)

**Script:** `general_scout_podcast_fresh_0827.py`  
**Term set:** 56 rotated niches (none in original 0821/0827 morning set)  
**Key change:** Widened `_valid_email` to accept `.org` and custom domains (not just ~20 allowlisted personal domains)  
**Run started:** Aug 29 ~13:00 UTC (cron job)  
**Status:** Interrupted by user message — final insert count not captured

## Terms with New Emails Found (Partial Output)

| Niche | Podcasts Checked | New Emails Found |
|-------|------------------|------------------|
| ambient music | 20 | 11 |
| lofi | 20 | 8 |
| ghost stories | 20 | 8 |
| paranormal | 20 | 8 |
| house music | 20 | 5 |
| techno | 19 | 5 |
| drum and bass | 20 | 5 |
| songwriting podcast | 20 | 7 |
| vocal coach | 20 | 4 |
| true crime | 20 | 3 |
| meditation podcast | 20 | 4 |
| classical guitar | 18 | 4 |
| jazz piano | 14 | 3 |
| jazz saxophone | 20 | 2 |
| lyric writing | 8 | 3 |
| music production | 20 | 4 |
| electronic music production | 16 | 2 |
| ableton | 8 | 3 |
| fl studio | 6 | 2 |
| mixing mastering | 4 | 1 |
| blues harmonica | 1 | 1 |
| fingerstyle guitar | 4 | 1 |
| pickle making | 6 | 3 |
| bird hunting | 13 | 2 |
| turkey hunting | 12 | 2 |
| archery bowhunting | 12 | 4 |
| ... (more terms still processing when interrupted) | | |

## Key Observations

1. **Rotated terms + widened domain filter = RESTORED YIELD** — The fresh 0827 script found active leads where the morning saturated run (original 37 niches, strict personal-domain allowlist) found zero.

2. **Music/creative niches are productive** — ambient, lofi, house, techno, drum & bass, songwriting, vocal coach all yielded multiple new emails.

3. **Storytelling/paranormal niches productive** — ghost stories, paranormal, true crime all yielded.

4. **Hobby/outdoor niches productive** — archery bowhunting (4), bird hunting (2), turkey hunting (2), pickle making (3).

5. **Widened domain filter is the critical fix** — The original script rejected `@customdomain.com` and `@org` emails. Podcast creators in these niches commonly use custom domains. The fresh 0827 script accepts them (blocklist approach: reject only role prefixes + hosting domains).

## Next Steps

- Re-run fresh 0827 script to completion to get final insert count
- Document final inserted vs found ratios
- Consider further term rotation for niches not yet tried
- Monitor if yield persists across multiple runs or if these niches also saturate quickly

## Related

- `references/aug29-terminal-saturation.md` — Morning run saturation diagnostic
- `references/personal-domain-allowlist-bug.md` — Root cause of 0-insert bug
- `references/podcast-terms-history.md` — Full term rotation history