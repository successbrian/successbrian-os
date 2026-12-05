General Scout: Podcast RSS Fresh Run — Sep 5 2026 (Altair)

## Fresh Term Detection
- 52 verified-fresh deep-cut terms used, with zero collisions vs 2,698 used terms
- **Critical**: Scan BOTH script directories for used-term detection:
  `/home/successbrian/scripts/` + `/home/successbrian/.hermes/profiles/altair/scripts`
- The `general_scout*.py` pool is split across both dirs — scanning one alone
  causes re-runs of exhausted niches and false "fresh" claims

## Guard-Testing Pattern
When exec'ing a podcast script to test its guards, **ALWAYS set** `ns = {"__name__": "not_main"}`.
**NEVER** use `{"__name__": "__main__"}` — the latter executes `if __name__ == '__main__': main()`
and re-runs the FULL scrape, re-inserting every row you just deleted in post-insert cleanup
(the email-only dedup guard does NOT survive a DELETE, so deleted rows get re-inserted
under new ids).

Correct pattern:
```python
ns = {"__name__": "not_main"}  # ALWAYS use this
exec(compile(src, "/path/to/script.py", "exec"), ns)
_ = ns['_is_business_name']
_v = ns['_valid_email']
```

## Email Validation — Blocklist (Fixed)
Replaced the broken `PERSONAL_DOMAINS` allowlist with a **blocklist approach**:
- Block role prefixes via local-part checks (`info@`, `admin@`, `support@`, etc.)
- Block known podcast-hosting/relay domains via **exact or subdomain match** (NOT substring):
  `anchor.fm`, `simplecast.com`, `transistor.fm`, `buzzsprout.com`, `libsyn.com`,
  `podbean.com`, `spreaker.com`, `megaphone.fm`, `example.com`, `sentry.io`,
  `acast.com`, `fountain.fm`, `podcastlibrary.org`, `adfreesounds.com`,
  `esound.space`, `libranovo.com`, `privaterelay.appleid.com`, `audiobookzap.com`,
  `mailinator.com`, `10minutemail.com`, `guerrillamail.com`
- Block bad TLDs: `png`, `jpg`, `jpeg`, `gif`, `svg`, `bmp`, `webp`, `ico`,
  `pdf`, `doc`, `docx`, `xls`, `xlsx`, `ppt`, `pptx`, `mp3`, `mp4`, `wav`,
  `mov`, `webm`, `avi`, `mkv`
- Accept all other domains including custom/`.org`/`.io`/business domains
- Use `domain == h or domain.endswith('.' + h)` for subdomain checking

## Verification Results (This Run)
- **Business-name guard**: 0 leaks (175 rejected)
- **Person-name gate**: all 24 names validated via `_looks_like_person_name()` + `COMMON_FIRST_NAMES`
- **Email blocklist**: 0 bad emails leaked; custom domains accepted; relay domains blocked
- **Dual dedup guard**: email-only + full_name+email cross-join — both conditions absent for insert
- **Source tag**: `general-scout:podcast-rss` correctly set on all inserts
- **New leads INSERTED**: 24 (cumulative podcast-rss total: 11,219)