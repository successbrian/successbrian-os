# Redroid Limitations (Current Build)

## GMS Gap
The Redroid image in use has **no Google Mobile Services**. This is a hard constraint
of the current build (emulator-based Android without Open GApps or MindTheGApps).

### What doesn't work:
- **Gmail app** — can't natively render Gmail OTPs
- **Google Play Store** — can't install Google apps
- **Google OAuth** — no AccountManager-based Google sign-in
- **Play Integrity / SafetyNet** — many apps refuse to run
- **Firebase / FCM** — push notifications, phone auth fail
- **Google Maps SDK** — apps crash without Play Services
- **Chrome** — not installed; Chrome requires Play Services for sync

### What works:
- **WebView-based browsing** — `org.chromium.webview_shell` loads any URL
- **Stock AOSP Browser** — `com.android.browser` at `/system/product/app/Browser2/`
- **HTTP/S network access** — curl/wget from host side
- **ADB commands** — full device control from host
- **Non-Google apps** — anything installed via ADB that doesn't depend on GMS

## Browser Capacity
- **WebView shell**: single-page browser, no tabs, no bookmarks, no password manager
- **Stock browser**: basic tab support, but no modern rendering features
- **Neither** is suitable for complex JS apps (Facebook, Instagram web client work partially)

## Account Management
- 0 accounts configured on device
- No account authenticators available
- Can't add Google accounts without Play Services
- Some SMTP/IMAP apps can be configured manually with app passwords

## Workarounds When Browser Access Is Needed
1. **For Facebook**: Use `curl` from the host with proper User-Agent/cookies
2. **For Instagram**: Use the public profile scraping approach (`curl + __INITIAL_STATE__`)
3. **For email**: Use IMAP/SMTP from host side with app passwords
4. **For Google auth**: Not possible on this device — use a different approach
5. **For captcha-heavy sites**: Browser-based interaction on Redroid is limited

## Future Improvement Options
- Rebuild Redroid image with GMS (Open GApps flash)
- Install F-Droid + alternative browser (Fennec/Firefox)
- Use ADB to install APKs directly (Chrome APK, Kiwi Browser)
