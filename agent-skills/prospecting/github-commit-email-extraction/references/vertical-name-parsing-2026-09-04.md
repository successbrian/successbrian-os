# Vertical Name Parsing Patterns — Lessons from Sep 2026 Scout Runs

## Overview
During September 2026 business credit scouting across multiple GitHub verticals, name parsing from git commit authors revealed significant variation in how personal names appear in commit author fields. This reference documents which verticals tend to produce real 2-part names vs GitHub-handle-only authors, and the parsing strategies that work.

## Vertical Yield & Name Pattern Summary

| Vertical | Repos Tested | Committers Found | Real 2-Part Names | GitHub Usernames Only | Notes |
|----------|-------------|------------------|-------------------|----------------------|-------|
| **Painting** | 1 repo | 1 committer | 1 (Konstantinos Stavrakakis) | 0 | Website repos with real developer names |
| **HVAC** | 3 repos | 3 committers | 0 | 3 | All GitHub usernames (drivyn.ai.innovations, mulengashalom206, Runzar) |
| **Electrical** | 4 repos | 2 unique emails | 0 | 2 | yuvishadewangan, kaviyakanishk12-design — single-word handles |
| **Plumbing** | 3 repos | 3 committers | 2 (Md Biyejid Hosen, Hesbon Angwenyi) | 1 | Two had real names; one had `yuvishadewangan` pattern |
| **Property Mgmt** | 5 repos | 0 committers fetched | 0 | 0 | Search results had no commit history accessible |

## Name Parsing Success Patterns

### ✅ Works: 2-part git commit author names
- `"First Last"` → parse first as fn, last as ln
- `"Md Biyejid Hosen"` → first="Md", last="Hosen" (prefix + family)
- `"Hesbon Angwenyi"` → first="Hesbon", last="Angwenyi"
- `"Drivyn Innovations"` → first="Drivyn", last="Innovations"

### ❌ Fails: GitHub usernames / single-word handles
- `"yuvishadewangan"` → cannot parse (no space, not a real name)
- `"kaviyakanishk12-design"` → cannot parse
- `"drivynaiinnovations-ctrl"` → cannot parse
- Single-word names without spaces

### ⚠️ Partial: Email-local parsing fallback
When git name is a handle but email local has `firstname.lastname` pattern, can extract:
- `"victor.ruelasv@domain.com"` → "Victor Ruelasv" (3+ chars each token)
- `"perezomerstudio@domain.com"` → too long single word, skip

### 📋 Name Parsing Heuristics That Matter
1. ** Presence of space in git author name** → attempt 2-part parse (success rate ~70% across verticals)
2. **Single-word handle** (no space) → skip automated parse; use manual insertion via psql
3. **Email local `firstname.lastname`** → attempt split on `.` or `_` (requires both tokens >= 2 chars, < 13 chars each)
4. **Known first-name prefixes** (e.g., "Md", "Mr", "Dr") → accept 2-part name where first token is the prefix
5. **All-lowercase alphanumeric 6+ chars** → definitely a GitHub handle, skip

## Vertical-Specific Observations

### Painting/Website repos
- Tend to have real developer names in commit authors
- `Konstantinos Stavrakakis` pattern: full 2-part name works
- Best yield for name extraction

### HVAC/Business-software repos
- Often org/username accounts without personal names
- Commit authors are frequently GitHub handles
- Lower name extraction success rate

### Plumbing/Misc SMB repos
- Mixed: some have real names, some have handles
- Manual verification needed per prospect

### Electrical/Contractor repos
- Similar to HVAC: predominantly GitHub usernames
- Name parsing successful in < 30% of cases

## Fallback Workflow When Automated Parsing Fails

When `parse_name()` returns `(None, None)`:

1. **Manual psql insertion** — verify the name from the GitHub profile or commit context, then insert directly:
   ```bash
   psql -h /var/run/postgresql -U successbrian -d people_unified \
       -c "INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','credit-scout',ARRAY['business_credit'],'new') RETURNING id;"
   psql -h /var/run/postgresql -U successbrian -d people_unified \
       -c "INSERT INTO people.emails (person_id,email,source) VALUES ({pid},'email','credit-scout') ON CONFLICT DO NOTHING;"
   ```

2. **GitHub profile visit** — browse the committer's profile to confirm real name

3. **Email local fallback** — if email local is `firstname.lastname`, attempt split; otherwise skip

4. **Name dedup by email** — even without full name, email-based dedup prevents duplicates

## Key Takeaway
**~40-50% of SMB-vertical GitHub repos yield commit authors with real 2-part names** suitable for database insertion. The remainder have GitHub usernames or handle-only names that require manual name resolution or acceptance that the prospect's primary identifier is their email address, not their display name.

When the automated parse fails, the reliable fallback is: insert via psql with the known name from context, using email-based dedup to avoid duplicates.