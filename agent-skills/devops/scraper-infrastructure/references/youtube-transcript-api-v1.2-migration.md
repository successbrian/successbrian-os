# YouTubeTranscriptApi v1.2.x API Migration

## Breaking Change
The `get_transcript()` class method was removed in youtube-transcript-api v1.2.x.

## Old API (pre-v1.2)
```python
from youtube_transcript_api import YouTubeTranscriptApi

# Direct class method call
transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
full_text = " ".join([t['text'] for t in transcript_list])
```

## New API (v1.2+)
```python
from youtube_transcript_api import YouTubeTranscriptApi

# Constructor-based, then instance method
yt_api = YouTubeTranscriptApi()
transcript = yt_api.fetch(video_id)
full_text = " ".join([t.text for t in transcript])
```

## With Proxy (2026 Cloud IP Bypass)
```python
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig

proxy_config = GenericProxyConfig(http_url="http://user:pass@proxy:8080")
yt_api = YouTubeTranscriptApi(proxy_config=proxy_config)
transcript = yt_api.fetch(video_id)
full_text = " ".join([t.text for t in transcript])
```

## Key Differences
| Aspect | Old (pre-v1.2) | New (v1.2+) |
|--------|---------------|-------------|
| Method | `YouTubeTranscriptApi.get_transcript(video_id)` | `YouTubeTranscriptApi().fetch(video_id)` |
| Proxy | `proxies=` kwarg to method | `proxy_config=` to constructor |
| Return | List of dicts with `['text']` key | Transcript objects with `.text` attribute |
| Install | `pip install youtube-transcript-api` | Same, but v1.2+ required |

## Pitfall
Passing `proxies=` to `.get_transcript()` in v1.2+ silently fails (method doesn't exist). You MUST use the constructor pattern with `proxy_config=`.