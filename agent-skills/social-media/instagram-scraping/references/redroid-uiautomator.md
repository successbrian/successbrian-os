# Redroid Instagram Automation (ADB + uiautomator)

Redroid is an Android container running on K11-Alpha. ADB is connected at `127.0.0.1:5556`.

## Device Specs

| Property | Value |
|----------|-------|
| Screen | 1080x1920, 320dpi |
| Browser | WebView Browser Tester (Chromium 125.0.6422.113 WebView) |
| Android | 11 (API 30) |
| ADB | Connected at `127.0.0.1:5556` |
| Play Services | NOT installed — no Gmail, no Play Store |
| Instagram APK | NOT installed — must be sideloaded |
| curl/wget/python | NOT available inside the container |

## Core Limitation — WebView is NAF

The WebView shell (`org.chromium.webview_shell/.WebViewBrowserActivity`) renders all page content inside a single `android.webkit.WebView` node marked `NAF` (Not Accessibility Friendly). uiautomator CANNOT see rendered JavaScript content — only the shell's own UI elements (URL bar, title) are visible. This means:

- Instagram mobile web is **useless** via WebView shell — the login page and all profile content are invisible to uiautomator
- The Instagram **app** (com.instagram.android) renders content natively, which uiautomator CAN read
- Live-streaming or rich-media interactions are not possible via this setup

## APK Download Approaches

### Approach 1: Aptoide API (WORKING — direct download URL)
The Aptoide API returns direct APK download URLs that work with curl (no CAPTCHA):
```bash
curl -sL "https://ws75.aptoide.com/api/7/apps/search?query=instagram&limit=1" | \
  python3 -c "import json,sys; d=json.load(sys.stdin); print(d['datalist']['list'][0]['file']['path'])"
```
This returns a `https://pool.apk.aptoide.com/...apk` URL. Download:
```bash
curl -o /tmp/instagram.apk "https://pool.apk.aptoide.com/...apk"
file /tmp/instagram.apk  # Should say "Android package (APK)"
adb -s 127.0.0.1:5556 install /tmp/instagram.apk  # "Success"
```

### Approach 2: Interactive browser
APKMirror, APKPure, and Uptodown all block curl/wget with CAPTCHAs. Requires interactive browser download, then upload to this machine.

### Approach 3: Telegram
If sent via Telegram, it lands in the chat but no Telegram client is running on this machine to auto-download it. Would need to be forwarded or re-sent via SCP/HTTP.

### Known Issue: x86_64 Compatibility
Redroid is x86_64 with ARM translation. Latest Instagram APK (v433, downloaded June 11 2026) installed successfully but crashed on launch with `data_app_native_crash` — Instagram's native libraries don't work through the ARM translation layer on Android 11. Needs an older version that included x86_64 native code, or the Instagram Lite APK.

## Install & Launch Instagram APK

```bash
# Install
adb -s 127.0.0.1:5556 install /path/to/com.instagram.android.apk

# Launch main activity
adb -s 127.0.0.1:5556 shell am start -n com.instagram.android/.activity.MainTabActivity

# Or launch directly to a profile
adb -s 127.0.0.1:5556 shell am start -a android.intent.action.VIEW \
  -d "https://www.instagram.com/sipology/" com.instagram.android

# Check if process is running
adb -s 127.0.0.1:5556 shell ps | grep instagram
```

## uiautomator Scraping (after Instagram app is running)

```bash
# Dump current screen hierarchy
adb -s 127.0.0.1:5556 shell uiautomator dump /sdcard/ui.xml
adb -s 127.0.0.1:5556 shell cat /sdcard/ui.xml

# Extract visible text
adb -s 127.0.0.1:5556 shell cat /sdcard/ui.xml | grep -o 'text="[^"]*"' | grep -v '^text=""$'

# Tap at coordinates (1080x1920 screen)
adb -s 127.0.0.1:5556 shell input tap 540 1200

# Scroll down (simulates finger swipe)
adb -s 127.0.0.1:5556 shell input swipe 540 1400 540 400 300
```

## Getting Past the Login Wall

The follower list is gated behind authentication. Three options:

### Option A: Instagram App (best, if compatible APK found)
Install APK, log in with @nodeameghan or a fresh account, use uiautomator to scrape.
The app renders follower lists natively — uiautomator CAN read them.

### Option B: Redroid as fresh IP for API
Logging into the Instagram app from Redroid (different IP, different device fingerprint) may reset the API rate limit that @nodeameghan hit on the host machine. The rate limit appears to be per-session, not per-account.

### Option C: Cross-reference handles via maigret
When API is rate-limited and APK isn't working, use maigret to find handles across platforms. A match on Instagram confirms the account exists.
```bash
maigret --json simple --timeout 20 --top-sites 30 "handle"
```
Report saved to `~/reports/report_{handle}_simple.json`.

## Existing Script

`~/.hermes/profiles/dead-mlm/scripts/redroid_ig_scraper.py` handles:
- Navigating to Instagram profile via WebView
- Tapping followers button
- Scrolling and capturing usernames via uiautomator
- Saving progress to files and DB
- Enriching captured usernames with free curl lookup
- Inserting into ecosystem_central.lead_scraper.oliabo_leads

Note: Currently targets WebView shell. For Instagram app, update the `am start` command.

## Useful ADB Diagnostics

```bash
# Check Android version
adb shell getprop ro.build.version.sdk
adb shell getprop ro.build.version.release

# Check CPU architecture
adb shell getprop ro.product.cpu.abi
adb shell getprop ro.product.cpu.abilist

# List installed packages matching pattern
adb shell pm list packages | grep instagram

# Get focused activity
adb shell dumpsys window windows | grep mCurrentFocus

# Check for crash logs
adb shell logcat -d | grep -i "insta\|crash\|fatal" | tail -20
```
