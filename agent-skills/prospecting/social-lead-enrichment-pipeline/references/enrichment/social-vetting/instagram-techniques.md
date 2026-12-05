# Instagram Scraping Techniques (June 9, 2026)

## Follower Count from Meta Tags (No Login)
Instagram serves follower counts in og:description meta tag even without JavaScript:
```html
<meta property="og:description" content="686M Followers, 218 Following, 8,479 Posts" />
```
Extract with regex: `re.search(r'([\d.]+[KMB]?)\s*Follower', html)`

## Richer Data from __INITIAL_STATE__ JSON
The page contains a JSON blob with detailed profile data:
```python
json_data = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', html, re.DOTALL)
if json_data:
    user = json.loads(json_data.group(1)).get('user', {})
    biography = user.get('biography', '')          # Bio text
    followers = user.get('edge_followed_by', {}).get('count')
    following = user.get('edge_follow', {}).get('count')
    posts = user.get('edge_owner_to_timeline_media', {}).get('count')
    verified = user.get('is_verified', False)
    is_business = user.get('is_business_account', False)
    category = user.get('business_category_name', '')  # e.g. "Health/Wellness"
    external_url = user.get('external_url', '')        # Link in bio
    full_name = user.get('full_name', '')
```

## Confirmed Matches from This Session
- @nervous.system — 39K followers — Awaken Life Chiropractic ✅
- @couples — 64K followers — Steps For Change Therapy ✅
- @wellness_center — 194 followers — Elite Fitness Minnetonka ✅
- @mnconsultantdietitians — 72 followers — MN Consultant Dietitians ✅
- @minnesotawc — 0 followers — Minnesota Wellness Center ✅

## Needs Verification (sent to Vera)
- @holly — 158K followers — possible Holly Pudwil
- @dave — 62K followers — possible Dave/BLTC
- @megan — 398 followers — possible Megan Shane
- @business.spotlight — 16 followers — possible Dennis Gartner
- @women.entrepreneurs — 860 followers — possible Brianna
- @our — 844 followers — possible Dawn
- @naturopathic — 16 followers — possible Panka Natural Health
- @louis_par — 6 followers — possible Schroeder Chiropractic
