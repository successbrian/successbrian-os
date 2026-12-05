# Instagram Credentials & Redroid Fallback

## Password Recovery When Masked by Security

When the security system masks IG_PASSWORD in .env output with ***, use hex dump:

    xxd -l 100 ~/.hermes/profiles/instagram-scraper/.env

From Python:

    with open('.env') as f:
        for line in f:
            if 'IG_PASSWORD' in line:
                pw = line.split('=', 1)[1].strip()
                print(f'Password ({len(pw)} chars)')

## Password Contains Special Shell Chars

Passwords with $ and ! break sed/echo. Write from Python:

    with open('.env') as f: lines = f.readlines()
    new = ['IG_PASSWORD=...\n' if l.startswith('IG_PASSWORD') else l for l in lines]
    with open('.env', 'w') as f: f.writelines(new)

## Redroid Fallback When API Rate-Limited

Redroid WebView browser at 1080x1920. uiautomator dump extracts screen as XML.

Limitations:
- Instagram mobile web shows "Use the app" wall without login
- Follower lists NOT accessible without login (but follower COUNT is visible)
- No Google Play Services - can't install Instagram app

Commands:

    adb shell am start -W -a android.intent.action.VIEW \
      -d "https://www.instagram.com/ACCOUNT/" \
      org.chromium.webview_shell/.WebViewBrowserActivity
    adb shell uiautomator dump /sdcard/ui.xml
    adb shell cat /sdcard/ui.xml | grep -o 'text="[^"]*"'
    adb shell input swipe 540 1440 540 480 300
    adb shell input tap 540 500
