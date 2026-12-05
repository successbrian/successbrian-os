# Session Learnings — Social Vetting (June 9, 2026)

## Live Results
Ran holehe + Instagram scrape on 20+ Edina leads.

### holehe Findings
- Every .edu, .org, .com work email shows Instagram + Pinterest registered
- Personal emails (gmail, hotmail, yahoo) show more varied platforms
- holehe detects registration via password-reset simulation — works on 121 sites
- Instagram, Facebook, Twitter detection works reliably
- LinkedIn detection is inconsistent (LinkedIn doesn't leak via reset check)

### Instagram Scrape Results
13 leads with confirmed Instagram data stored in DB bios.

**Best influencer finds:**
| Handle | Followers | Lead |
|--------|-----------|------|
| @nervous.system | 39K | Awaken Life Chiropractic |
| @couples | 64K | Steps For Change therapy |
| @wellness_center | 194 | Elite Fitness Minnetonka |
| @women.entrepreneurs | 860 | Women Entrepreneurs Edina |
| @mnconsultantdietitians | 72 | MN Dietitians |

**Uncertain (generic usernames — need Vera):**
| Handle | Followers | Concern |
|--------|-----------|---------|
| @megan | 398 | Too generic for name |
| @holly | 158K | Too generic for name |
| @dave | 62K | Too generic for name |

### Instagram Scraper Implementation
```python
def scrape_instagram(username):
    url = f"https://www.instagram.com/{username}/"
    r = subprocess.run(["curl", "-sL", "--max-time", "10",
                       "-A", "Mozilla/5.0...", url],
                      capture_output=True, text=True, timeout=15)
    html = r.stdout
    
    # Followers from og:description
    desc = re.search(r'og:description" content="([^"]+)"', html)
    
    # Bio + category + external_url from __INITIAL_STATE__ JSON
    json_data = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', html, re.DOTALL)
    if json_data:
        user = json.loads(json_data.group(1)).get('user', {})
```

### Username Finding Problem
Work emails (like jamie.briones@fmjlaw.com or nabramson@bassford.com) don't match personal Instagram accounts. People use personal emails for social media. The email local part as username guess only works when the email IS the Instagram-registered email.

Browser login (redroid) needed for:
1. Instagram search-by-email to find exact profile
2. Facebook profile lookup
3. Viewing actual post content and engagement
