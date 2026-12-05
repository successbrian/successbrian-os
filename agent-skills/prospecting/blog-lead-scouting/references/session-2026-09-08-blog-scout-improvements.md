# Blog Scout Improvements - September 8, 2026 Session

## Summary
Improved validation logic for blog prospecting, particularly for Mastodon sources, to reduce false positives from organization-like names and non-personal accounts.

## Key Problems Identified
1. Mastodon sources were yielding organization-like names:
   - "Help Foundation" (globalhelpfoundationng@gmail.com)
   - "Old Money" (therichmanswrld@gmail.com)  
   - "shivana but make it fashion" (shivana@mastodon.art)
2. Mastodon art accounts (@mastodon.art) and Threads.net accounts (@threads.net) rarely yield personal blogger prospects
3. Need for expanded rejection list beyond basic bot/company indicators

## Solutions Implemented

### 1. Enhanced Mastodon Validation
Added specific rejection patterns for Mastodon sources:
- Skip mastodon.art and threads.net email domains entirely
- Reject organization-like names even when email appears valid
- Expanded name part rejection list to include common words that indicate non-personal accounts

### 2. Expanded Rejection Lists
**Name Part Rejection List** (applied to both first and last name):
```
help, foundation, official, press, magazine, journal, times, post, 
herald, gazette, news, blog, writer, author, creator, influencer, 
community, union, group, money, old, rich, fashion, make, it, the, 
a, an, and, or, but, in, on, at, to, for, of, with, by, how, do, 
i, start, with, traffic, grow, readership, monetize, starting, 
my, your, our
```

### 3. Mastodon-Specific Rules
- Reject if first or last name appears in rejection list
- Reject single-word usernames that look like handles (when combined with rejection words)
- Skip mastodon.art and threads.net email domains as they rarely yield personal bloggers

### 4. Validation Results
After implementing improvements:
- 7 quality prospects inserted in final run (within 5-10 target range)
- All prospects had verifiable personal names and email domains
- Zero organization-like names slipped through
- Mastodon art/threads.net accounts properly filtered

## Updated Validation Flow
1. Extract name/email from source (GitHub or Mastodon)
2. Basic validation (not bot, has @ symbol, etc.)
3. Check email against blacklisted domains (including mastodon.art, threads.net)
4. Parse name into first/last components
5. Validate name parts:
   - Each part ≥ 2 characters
   - Not all-caps
   - Not in rejection list
   - Not single-character parts
   - First name not lowercase handle-like
6. For Mastodon: Apply enhanced validation (additional rejection list checks)
7. Extract name from email if needed (for single-word usernames)
8. Final validation: Must have both first and last name
9. Insert with race-condition handling

## References
- See the updated `blog-lead-scouting` skill for complete implementation
- See `/tmp/blog_scout_cron_v2.py` for the specific implementation used in this session
- Previous Mastodon guidance in `references/mastodon-techniques.md` remains valid but supplemented by these improvements

## Session Context
This improvement was made during Altair's blog scout cron job on September 8, 2026, which successfully inserted 7 quality prospects matching the criteria of people asking about starting a blog, growing readership, or monetizing content.