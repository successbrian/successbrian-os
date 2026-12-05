# Name Validation Patterns

## Problem

Scraping tools save page titles as person names. When `scraper.py` finds an email on a page,
it associates it with the page title — not the actual person's name. This means we get entries like:

```
"13 Best Things to Do in Wayzata, Minnesota (From a Local)" → klkroeger@gmail.com
"Business model of MLM - GSP MLM Softwares & Plugins" → gspmlmsoftware@gmail.com
"Contact Us" → trevor@tagpn.com
"Whole Healt" → caroline@doctorcaroline.com
"Nervous System" → awakenlifechiro@gmail.com
```

## Solution

Two-layer approach:

1. **Scheduler filter (last resort):** Regex pattern in `email-send-scheduler.py` that
   blocks obviously non-person names from being scheduled for sends:
   ```
   full_name !~* '^(about |account sign|business |contact us|couples therapy|event:|
     healthy mood|minnesota |nervous system|our |rezervace|snap fitnes|the |whole healt|
     women |13 best|things to do)'
   full_name !~* 'mlm softwares|yogaspace'
   ```

2. **Scrape → extract pipeline (root fix):** `scraper.py` saves raw data to `scrape_raw`,
   and `extractor.py` runs multi-step extraction (URL path → title → description → email
   local → body context) to find the REAL person name. See `scrape-extractor-pipeline.md`.

## When to Update the Filter

If a new non-person name appears in a send queue, add its prefix to the scheduler's
regex pattern. Common prefixes: article titles ("13 best", "top 10"), business names
("whole health", "nervous system"), page sections ("contact us", "account sign in"),
generic descriptions ("our practitioners", "the best").
