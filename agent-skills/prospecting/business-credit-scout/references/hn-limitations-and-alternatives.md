# HN API Limitations and Alternative Platforms — Business Credit Scout

## When HN Comment Mining May Not Yield Results

Based on operational experience (Sep 2026), certain HN API searches for business/financial topics
may not produce email addresses in comments, even when the search returns relevant hits.

### Characteristics of Low-Yield HN Searches

Searches with these traits often return comments without contact information:

1. **Technical/financial regulatory topics**: `"EIN" "business" "email"`, `"SEC" "filing" "contact"`
2. **Breach/security incident discussions**: `"data breach" "customer" "email"` (when discussing specific incidents)
3. **Policy/debate threads**: `"regulation" "small business" "compliance"`
4. **Product/tool discussions**: `"accounting software" "recommendation"` (when focused on features)

### Why This Happens on HN

- HN culture emphasizes technical discussion over networking/contact sharing
- Financial/business threads often focus on analysis, not lead generation
- Users sharing contact info in comments may be flagged as promotional/spam
- Email addresses in comments get harvested quickly, so users avoid sharing them

### Alternative Platforms to Consider

When HN searches for business credit leads yield no emails, consider these platforms:

#### 1. Reddit
- Subreddits: r/smallbusiness, r/entrepreneur, r/startups, r/personalfinance
- Search strategy: Look for "looking for credit", "need funding", "business loan" posts
- Advantage: Users often share contact info when seeking help/services

#### 2. Twitter/X
- Advanced search: `"need business credit" OR "looking for funding" lang:en`
- Look for: Recent tweets (last 7-14 days) with engagement (replies, quotes)
- Advantage: Real-time intent signaling, direct contact requests

#### 3. Business Forums & Communities
- Sites: Warrior Forum, Digital Point, BizWarriors, Industry-specific forums
- Look for: "Seeking lenders", "Credit application help", "Funding options" threads
- Advantage: Targeted business audience actively seeking services

#### 4. LinkedIn (when accessible)
- Search: `"small business owner" AND ("need funding" OR "seeking credit")`
- Look for: Recent posts/articles requesting financial assistance
- Note: May require API access or alternative methods

### Decision Framework

Use this flowchart to determine when to pivot from HN:

```
HN Search Results → Extract Emails → Emails Found? 
        ↓ No
Low-yield search pattern? (regulatory, breach, debate, product discussion) 
        ↓ Yes
Pivot to: Reddit → Twitter/X → Business Forums
        ↓ No
Try different HN search phrases (see aug29-hn-api-learnings.md §3)
```

### Recommended Search Phrases by Platform

**Reddit**: `"need business loan"`, `"seeking funding"`, `"credit line help"`, `"small business financing"`

**Twitter/X**: `"looking for business credit"`, `"need funding for my business"`, `"seeking investors"`, `"business loan advice"`

**Business Forums**: `"credit application"`, `"funding request"`, `"investor sought"`, `"loan recommendation"`

### Verification Note

When pivoting to alternative platforms, apply the same post-insert verification
checklist (`references/post-insert-verification-checklist.md`) to validate
extracted names and emails before considering them as viable prospects.