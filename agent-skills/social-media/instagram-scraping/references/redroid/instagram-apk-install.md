# Instagram APK on Redroid — Installation & Login

## Why

Instagram's mobile API (instagrapi/instaloader) has aggressive rate limiting. The Redroid Android container provides a device-level workaround:
- Different device fingerprint from the host machine
- Instagram app renders follower lists natively
- Can scroll and extract via uiautomator

## Prerequisites

- Redroid running and ADB connected (`adb devices` → `127.0.0.1:5556 device`)
- Instagram APK file (download from APKMirror or similar)
- Instagram account credentials

## Installation

```bash
# Push APK to device and install
adb -s 127.0.0.1:5556 install /path/to/instagram.apk

# Verify installation
adb -s 127.0.0.1:5556 shell 'pm list packages | grep instagram'
# Expected: package:com.instagram.android
```

## Login via ADB

```bash
# Launch Instagram
adb -s 127.0.0.1:5556 shell 'am start -W com.instagram.android/.activity.FeedTabActivity'

# Wait for login screen, then type credentials
adb -s 127.0.0.1:5556 shell 'input text <username>'
adb -s 127.0.0.1:5556 shell 'input keyevent 66'  # Enter/Next
sleep 2
adb -s 127.0.0.1:5556 shell 'input text <password>'
adb -s 127.0.0.1:5556 shell 'input keyevent 66'  # Enter/Login
```

## Scraping Follower Lists via uiautomator

Once logged in, use the Instagram app to navigate to a profile and view followers:

```bash
# Navigate to @sipology profile
adb -s 127.0.0.1:5556 shell 'am start -W -a android.intent.action.VIEW \
  -d "https://www.instagram.com/sipology/" com.instagram.android'

# Wait for load, then tap followers count area
sleep 3
adb -s 127.0.0.1:5556 shell 'input tap 540 500'  # Adjust Y coordinate

# Scroll and capture
adb -s 127.0.0.1:5556 shell 'uiautomator dump /sdcard/ui.xml'
adb -s 127.0.0.1:5556 shell 'cat /sdcard/ui.xml | grep -oP "text=\"[^\"]*\"' | grep -v "^text=\"\"$"
adb -s 127.0.0.1:5556 shell 'input swipe 540 1400 540 400 300'  # Scroll down
```

A complete scraper script (`redroid_ig_scraper.py`) exists at `~/.hermes/profiles/dead-mlm/scripts/` that automates the scroll-and-capture loop.

## Downloading the APK

APK mirrors often block direct curl/wget downloads. Options:
1. Download via browser on your local machine, then SCP to the server
2. Use a phone to download and transfer
3. Send via Telegram (file arrives in the Hermes agent's Telegram inbox)
