# YouTube Cloud IP Block Bypass (2026)

## The Problem
YouTube aggressively blocks transcripts requested from cloud server IPs (like Hostinger VPS). A naked `youtube-transcript-api` call throws `IpBlocked` within hours.

## The Bypass
Route through a residential proxy using `GenericProxyConfig`.

```python
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig

PROXY_URL = os.getenv("RESIDENTIAL_PROXY", "")
YT_PROXY = GenericProxyConfig(http_url=PROXY_URL, https_url=PROXY_URL) if PROXY_URL else None

# v1.2.4+ API: constructor-based with proxy_config, then .fetch()
if YT_PROXY:
    yt_api = YouTubeTranscriptApi(proxy_config=YT_PROXY)
else:
    yt_api = YouTubeTranscriptApi()

transcript = yt_api.fetch(video_id)  # NOT .get_transcript()
full_text = " ".join([t.text for t in transcript])
```

## Critical API Change (v1.2.x)
The `get_transcript()` class method was removed in youtube-transcript-api v1.2.x. The new API uses:
- `YouTubeTranscriptApi()` constructor (optionally with `proxy_config`)
- `.fetch(video_id)` instance method

Passing `proxies=` kwarg to `.get_transcript()` does NOT work in v1.2.x — you MUST pass `proxy_config` to the constructor.

## Pitfall
If `RESIDENTIAL_PROXY` env var is empty/undefined, `YT_PROXY` will be `None` and the API will use direct connections (which will be IP-blocked from cloud VPS). Always set the proxy env var or the script will fail silently after the first block.