# Instagram Mobile Web Scraping via Redroid

Using uiautomator + ADB to scrape Instagram content from the Redroid browser.

## Challenge

Instagram mobile web blocks follower lists and profile details when not logged in. The page shows a "Use the app" interstitial. Followers are NOT accessible from the mobile web without a logged-in session.

## What DOES Work (No Login)

Public profile data IS visible via uiautomator dump:
- Follower count (e.g., "17,824")
- Following count
- Bio text
- Display name
- Post count
- Posts (thumbnails + captions)

## Extracting Data via uiautomator

```bash
# 1. Navigate to profile in WebView browser
adb -s 127.0.0.1:5556 shell am start -W -a android.intent.action.VIEW \
  -d "https://www.instagram.com/USERNAME/" \
  org.chromium.webview_shell/.WebViewBrowserActivity

# 2. Wait for page load
sleep 6

# 3. Dump UI hierarchy to XML
adb -s 127.0.0.1:5556 shell uiautomator dump /sdcard/ui.xml
adb -s 127.0.0.1:5556 shell cat /sdcard/ui.xml

# 4. Extract text nodes
adb shell cat /sdcard/ui.xml | grep -o 'text="[^"]*"' | grep -v '^text=""$'
```

Key text elements visible on a profile page:
- `text="sipology"` — username
- `text="Sipology"` — display name
- `text="17,824"` — follower count
- `text=" followers"` — follower label
- `text="Not your café's matcha..."` — bio snippet
- `text="Posts"`, `text="Reels"`, `text="Tagged"` — tabs

## What Does NOT Work (Requires Login)

- Scrolling through full follower list
- Accessing the followers sheet/popup
- Viewing following list
- DMs or any authenticated feature

## Tapping Elements via ADB

Uiautomator position coordinates can be used to tap elements:

```bash
# Tap the "17.8K followers" button (coordinates from bounds)
adb shell input tap 380 500
```

The `bounds` attribute from the XML gives the clickable area. Center point:
- start_x = (bounds[0] + bounds[2]) / 2
- start_y = (bounds[1] + bounds[3]) / 2

## Scrolling

```bash
# Swipe up (scroll down)
adb shell input swipe 540 1400 540 400 300
```

## Instagram Search API (if session cookie available)

The Instagram web search API returns JSON:

```
GET https://www.instagram.com/web/search/topsearch/?query=KEYWORD
Headers: Cookie=<session>, X-IG-App-ID=936619743392459
```

Returns: `{users: [{user: {username, full_name, follower_count, biography, ...}}]}`

Requires a valid Instagram session cookie. Our session file at `~/.instaloader/instagrapi-session-nodeameghan.json` may have an expired cookie if the account is rate-limited.

## When to Use This Approach

- Scraping individual public profiles for follower stats + bio data (works, no login)
- Tapping known UI elements via coordinates (fragile but works)
- NOT for bulk follower list extraction — that needs the IG app or API with a fresh session
- Best used as a fallback when the IG daemon is rate-limited
