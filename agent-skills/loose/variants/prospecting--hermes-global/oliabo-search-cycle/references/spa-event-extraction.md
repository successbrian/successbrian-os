# SPA / JS-Heavy Site Event Extraction

When browser tools fail (timeout, cron-mode restrictions, or Wix/React SPAs that don't render server-side), use `curl -sL + grep` to extract event dates from the raw HTML. Wix sites serve a full SPA shell (JS bundle + serialized data in `<script>` tags or meta tags) rather than server-rendered content, but critical metadata often survives in plaintext.

## Technique

```bash
# 1. Download the full page HTML (with browser User-Agent)
curl -sL -o /tmp/page.html --user-agent "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" "https://example.com"

# 2. Extract date patterns — Wix tends to write dates in human-readable format
#    in meta descriptions, titles, or JSON blobs
grep -oP '(July|August|September|October) [0-9]{1,2},? 2026' /tmp/page.html | sort -u

# 3. Extract structured event info from meta tags and the <title>
grep -oP '<title>[^<]+</title>' /tmp/page.html
grep -oP 'content="[^"]*(Expo|fitness|health|wellness|bodybuilding)[^"]*"' /tmp/page.html

# 4. Extract venue/location from meta description or page text
grep -oP '(Georgia|Atlanta|Convention Center|Stadium|Park|Center)[^<.]*' /tmp/page.html | sort -u

# 5. Confirm exact date with tighter regex (July 18 pattern, single-day events)
grep -oP '[A-Z][a-z]+ [0-9]{1,2}, 2026' /tmp/page.html | sort -u
```

## Why This Works on Wix Sites

Wix SPAs embed key metadata in:
- `<meta property="og:title">` — Event name
- `<meta property="og:description">` — Event description with date + venue
- `<meta name="description">` — Same data, different attribute
- `<title>` — Human-readable page title
- Server-rendered JSON in `<script>` tags (Wix viewerModel)

The page text (via `grep`) also contains the event marketing copy embedded in the SPA bundle as string literals — Wix's Rspack bundler serializes the marketing text into the JS bundle as plain strings. These are grep-able despite not being visible in the DOM.

## When to Use vs. Browser

| Tool | Use Case |
|------|----------|
| Browser | Complex layout, interactive forms, CAPTCHA, visual verification |
| `curl + grep` | Cron-mode, SPAs with known patterns, timeout recovery, quick date extraction |
| `curl + grep` first | Always try this first — it's instant. Fall back to browser only if no dates found |

## Pitfalls

- **False positives from unrelated dates** — Calendar widgets, font-face declarations (`July 2026, U+2030…`), and cookie expiry strings all contain date-like patterns. Validate by context: a real event date appears near the event name, description, or ticket URL.
- **Encoding issues** — Wix can use Unicode-range strings in `@font-face` declarations (e.g. `U+2026`). Filter with `grep -v 'U+'` or `grep -v 'font-face'` to exclude.
- **JS-encrypted dates** — Some sites encrypt dates with JS that only renders in-browser. In that case, `curl` returns no dates — fall back to browser.
- **Large HTML** — Wix pages can be 1-2MB. `grep` is fast enough, but avoid reading the full file with `cat | grep` anti-patterns. Use `grep` directly on the file.
