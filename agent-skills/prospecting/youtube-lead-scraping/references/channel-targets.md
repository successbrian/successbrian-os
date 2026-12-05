# YouTube Channels — Lead Source Targets

## Configured Channels (as of June 11, 2026)

| Channel | YouTube ID | Focus | Est. Yield/Run |
|---------|-----------|-------|---------------|
| Gundry MD | UC4ODXZL2r3XepieV0uoRjNA | Health/wellness | ~140 |
| Dr. Steve Turley | UCCsiAKRKcgzA_372WbXNBaw | Politics/commentary | ~170 |
| Benny Johnson | UCLdP3jmBYe9lAZQbY6OSYjw | Politics/commentary | ~250 |
| Tony Robbins | UCJLMboBYME_CLEfwsduI0wQ | Self-help/business | ~150 |
| Dean Graziosi | UCOnWTeJRZLVLKsZicgSLcFQ | Business/entrepreneurship | ~100 |
| Anik Singhal | UCinyEr-Fly9Yp1zMFx_D0cQ | Marketing/AI | ~16 |
| Al Bladez | UCVfcVnPae2JerM0iRT82aVQ | Entertainment/motivation | ~275 |

**Note:** Donald Trump Jr (UC...sqOA) returns 0 videos via the search method — handle mismatch.

## How to Add a New Channel

```bash
# Find channel ID
yt-dlp --flat-playlist --print "%(channel_id)s|%(channel)s" --playlist-end 1 "ytsearch:<name> official channel"
```

Add to the CHANNELS list in the scraper script:
```python
{"id": "UC...", "name": "Display Name", "search": "search term used in ytsearch"}
```

## Performance

First run (all 7 channels, 3 videos each, 100 comments max): **1,094 new unique leads** in ~5 minutes.

Per-channel yield varies:
- High engagement (Al Bladez, Benny Johnson): 250-300 per run
- Medium (Gundry, Turley, Robbins, Graziosi): 100-170 per run
- Low (Anik Singhal): ~16 per run (niche, small channel)
