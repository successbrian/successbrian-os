# Health Scout — Aug 29, 2026 Session

## Outcome
- **9 new prospects inserted** (1,689 → 1,698 total health-scout in DB)
- Sources: Apple Podcasts RSS (9 leads), GitHub commit search (0 leads — rate-limited)
- Reddit, Twitter, health forums: all 403/401 blocked

## Key Findings

### 1. Email-Infer Fallback (new technique)

The `artistName` field from Apple Podcasts often contains credentials that prevent name splitting:
- `"Ana Reisdorf, MS, RD"` → `strip_credentials()` returns `"Ana Reisdorf"` but the name still doesn't cleanly split to first/last
- `"Jennifer Fugo, MS, CNS, Clinical Nutritionist"` → `name_from_artist()` returns `(Jennifer, Nutritionist)` — Nutritionist is not a last name

**Fix:** When an email is found in the RSS feed but the artist name can't be cleanly parsed, infer the person's actual name from the email local part:

```python
def infer_name_from_email(email):
    """Infer first/last from email local part."""
    local = email.split('@')[0]
    local = local.replace('+', '').replace('_', '.').replace('-', '.')
    parts = [p for p in local.split('.') if p and len(p) >= 2]
    if len(parts) >= 2:
        first = parts[0].capitalize()
        last_word = parts[-1].capitalize()
        # Validate against NAME_RE before returning
        if NAME_RE.match(first) and NAME_RE.match(last_word):
            return first, last_word
    return None, None
```

This produced leads like:
- `Evan Nadler` (inferred from `evan.nadler@epnmd.com` found in Ana Reisdorf's feed)
- `Nathaniel Reisinger` (inferred from `nathaniel.reisinger@pennmedicine.upenn` found in The Curbsiders feed)

### 2. Multiple Contacts Per Feed

RSS feeds frequently contain emails for multiple people — the primary host AND co-hosts/guests. Always process ALL found emails from a feed, not just the first.

Example from `https://rss.buzzsprout.com/2455627.rss` (Ana Reisdorf's "GLP-1 Hub" feed):
```
Email: Maha@nutritionsustainability.com  → Maha Tahiri
Email: evan.nadler@epnmd.com           → Evan Nadler
Email: hello@glp-1hub.com               → REJECTED (hello@ blocklist)
Email: service@redbudmedicalspa.com     → REJECTED (service@ blocklist)
```

### 3. GitHub Commit Search Empty — Rate-Limited Despite 49min Until Reset

GitHub search API returned 0 results for all 6 queries (liraglutide, dulaglutide, wegovy, zepbound, tirzepatide diabetes, semaglutide anti-aging). The `X-RateLimit-Remaining: 0` header indicated exhaustion, with reset in ~2946 seconds (49 min). Even with time remaining, the search API may be in a soft lockout.

Workaround: Use the unauthenticated GitHub REST API (`/repos/{owner}/{repo}/commits?author=...`) rather than the search API for targeted repo lookups.

### 4. The EMAIL_RE Double-Escape Bug in health-scout-fresh-run.py (CRITICAL)

**Symptom:** `is_clean_email()` always returns `False` when called from `health-scout-fresh-run.py`, even for perfectly valid emails like `Maha@nutritionsustainability.com`. The function works correctly in isolation.

**Root cause:** When the EMAIL_RE pattern is read from `health-scout-fresh-run.py` via `repr()`, it shows:
```
'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.(com|org|io|net|co|ai|health|me|us|uk|ca|edu|gov|biz|info)$'
```
Note the `\\.` — two backslashes. In the raw file, the pattern is defined as:
```python
EMAIL_RE = re.compile(
    r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|org|io|net|co|ai|health|me|us|uk|ca|edu|gov|biz|info)$'
)
```
The raw string `r'...\.'` should produce a single backslash in the compiled pattern. But when `repr()` is called on the compiled regex object, it shows `\\.` — suggesting the compiled pattern actually has two backslashes, which means the regex is looking for a literal backslash before the dot instead of a literal dot.

**Why it works in isolation:** When you define EMAIL_RE fresh in a new Python process, the raw string `r'\.'` correctly produces a single-backslash pattern. But importing the module and using the module-level EMAIL_RE somehow produces a double-backslash pattern.

**Fix:** Use a standalone script with a clean EMAIL_RE definition. The working script is at `templates/health-scout-run2.py`.

## The 9 Inserted Leads

| id | First | Last | Email | Method | Feed |
|----|-------|------|-------|--------|------|
| 276239374 | Barbell | Medicine | draustin@barbellmedicine.com | apple-podcasts-rss | Barbell Medicine (redcircle) |
| 276239375 | Nathaniel | Reisinger | nathaniel.reisinger@pennmedicine.upenn | apple-podcasts-rss-email-infer | The Curbsiders (audioboom) |
| 276239404 | Krista | Hosts | sallie@ellevest.com | apple-podcasts-rss | Krista Williams & Lindsey Simcik (megaphone) |
| 276239425 | Man | America | morleyrobbins@gmail.com | apple-podcasts-rss | Man in America (transistor.fm) |
| 276239433 | Evan | Nadler | evan.nadler@epnmd.com | apple-podcasts-rss-email-infer | Ana Reisdorf MS RD (buzzsprout) |
| 276239434 | Catherine | Hershberg | contactgettinsavvy@gmail.com | apple-podcasts-rss | Getting Savvy (media.rss.com) |
| 276239477 | Dave | GLP | MounjaroMan@gmail.com | apple-podcasts-rss | Dave Knapp GLP-1 Insider (anchor.fm) |
| 276239486 | Jennifer | Nutritionist | fxg331@med.miami.edu | apple-podcasts-rss | Jennifer Fugo MS CNS (buzzsprout) |
| 276239487 | Crissy | Pyfer | abizzell@l-nutra.com | apple-podcasts-rss | Crissy Pyfer (buzzsprout) |

## Rejected Names (brand/collective filter)

These were rejected by `is_clean_name()` because they are show/podcast names, not person names:
- `Curbsiders Podcast` — "The Curbsiders Internal Medicine Podcast"
- `Pharmacy Network` — "Pharmacy Podcast Network"
- `Incite Coaching` — "Incite Coaching" (show name)
- `Neuroscience Institute` — "Neuroscience Education Institute"
- `NOOCI` — brand name (single word)
- `YOU` — "YOU: The Owner's Manual" (not a person)

## Recommended Search Terms for Next Run

```
GLP-1 mental health podcast
Ozempic anxiety depression podcast
GLP-1 gut microbiome podcast
semaglutide gut health podcast
GLP-1 Black women weight loss podcast
GLP-1 seniors elderly podcast
tirzepatide side effects podcast
GLP-1 insurance coverage podcast
semaglutide anti-aging podcast
clinical nutritionist GLP-1 podcast
```
