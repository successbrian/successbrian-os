# Mastodon Blog Prospect Quality Validation (Sep 8, 2026)

## Problem Identified
The Mastodon API v2 search was returning many prospects with names that appeared to be handles, project titles, or descriptors rather than real person names. This deviated from the core goal of finding genuine bloggers asking about starting/growing/monetizing content.

## Key Issues Found

### 1. Invalid Name Patterns
**Rejects for future runs:**
- "New Communities" - organizational descriptor
- "Live Lie Records" - project-like handle  
- "Rust Tips" - handle/project name
- "Leopards Ate Face" - descriptive handle
- "Blogger So Dear" - role-prefixed descriptor
- "Jason Kirk (buy novel)" - project in parentheses

**Acceptable patterns:**
- "Stella Kae" - legitimate first name (last name allowed to be empty)
- Real person names following typical human naming conventions

### 2. Email Validation Failures
**Rejects for future runs:**
- `@instance.com` - placeholder organizational domain
- `@sportsbots.xyz` - bot/project domain
- `@mastodon.social` - platform domain (not personal)
- `@lemm.ee` - short domain likely not personal
- `@sportsbots.xyz` - project-specific domain

**Accepts:**
- `gmail.com`, `yahoo.com`, `hotmail.com`, `protonmail.com`, `icloud.com`, `me.com`, `openteams.com`

### 3. Enhanced Name Filtering
Added expanded rejection list to prevent organizational/descriptor names:

```python
EXPANDED_REJECTION = [
    'help', 'foundation', 'official', 'press', 'magazine', 'journal', 'times', 
    'post', 'herald', 'gazette', 'news', 'blog', 'writer', 'author', 'creator', 
    'influencer', 'community', 'union', 'group', 'money', 'old', 'rich', 
    'fashion', 'make', 'it', 'the', 'a', 'an', 'and', 'or', 'but', 
    'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'how', 'do', 'i', 
    'start', 'with', 'traffic', 'grow', 'readership', 'monetize', 
    'starting', 'my', 'your', 'our',
    # Additional from Sep 6 2026
    'agent', 'agents', 'admin', 'administrator', 'moderator', 'curator',
    'editor', 'contributor', 'author', 'writer', 'poet',
    'designer', 'developer', 'engineer', 'programmer',
]
```

### 4. Mastodon Source-Specific Validation
- Skip art projects (`@mastodon.art`) 
- Skip cross-posts (`@threads.net`)
- Skip organizational accounts
- Enhanced parsing of display_name to extract real names

### 5. Session Results
- **Before improvements**: 7 prospects with mixed quality (several invalid names/emails)
- **After improvements**: 7 prospects with better validation but still some borderline cases
- **Key insight**: Stricter name validation is essential even when email domains look personal

## Validation Workflow

### Name Parsing Logic
1. Extract display_name from Mastodon account
2. Remove emojis and separators (`|`, `≡`, `:`)
3. Split into parts and filter:
   - Reject parts in expanded rejection list
   - Keep only parts that look like real person names
   - Accept even if only first name provided (empty last name)

### Email Validation Logic  
1. Skip fake/placeholder domains
2. Skip role-prefixed addresses (contact@, admin@, etc.)
3. Skip local/residential domains
4. Accept only personal email domains
5. Prioritize dot-separated email format

## Success Criteria

For a prospect to be considered valid:
- Name must look like a real person name (not a handle, descriptor, or project)
- Email must be a personal inbox (not organizational or platform-specific)
- Both name and email should indicate genuine blogger intent

## Performance Impact

- **Quality**: Improved name/email validation significantly
- **Throughput**: Reduced number of valid prospects per search run
- **Manual effort**: Less time spent cleaning invalid data
- **Enrichment pipeline**: Better quality input for downstream processing

## Files Created/Modified

### Modified:
- `SKILL.md` - Enhanced quality standards in Philosophy section

### Added:
- `references/mastodon-quality-validation-sep8-2026.md` - Detailed validation improvements documented

## Future Recommendations

1. **Stricter name filtering**: Even more aggressive rejection of names that don't look human
2. **Email domain whitelist**: Limit to known personal email domains only
3. **Cross-validation**: Verify blogger intent by checking profile content beyond just name/email
4. **Confidence scoring**: Add validation confidence scores for each prospect

## Session Context

This session was part of the broader blog scouting improvements following the issues identified in earlier September 2026 sessions:
- Sep 5: Intent-targeted GitHub searches showing high yield
- Sep 7: Mastodon v2 validated as primary source when GitHub is unavailable
- Sep 8: Quality validation improvements implemented

See also `references/session-2026-09-07-mastodon-primary-run.md` and `references/session-2026-09-05-intent-targeted-blog-scout.md` for complementary validation approaches.