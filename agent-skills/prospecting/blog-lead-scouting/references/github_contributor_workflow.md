# Blog Lead Scouting: GitHub Contributor Workflow

## Overview
This document details the refined workflow for extracting blog-related leads from GitHub repository contributors, developed and tested on Aug 26, 2026.

## Step-by-Step Workflow

### 1. Repository Selection
Target these high-yield blogging-related repositories:
- **Headless CMS**: Strapi, Directus, Payload, Sanity, WinterCMS
- **Static Site Generators**: Jekyll, Docusaurus, Hugo
- **Blog-Adjacent**: FreshRSS, Plausible Analytics, Giscus

### 2. Contributor Extraction
For each repository:
```bash
# Clone with limited depth for speed
git clone --depth=50 https://github.com/OWNER/REPO.git
cd REPO

# Extract unique contributors (author name|email)
git log --format='%an|%ae' --no-merges | sort -u > contributors_raw.txt

# Filter out bots and noreply addresses
grep -v '@users.noreply.github.com' contributors_raw.txt | \
grep -v -i 'dependabot\[bot\]' | \
grep -v -i 'squiggler-app\[bot\]' | \
grep -v -i 'jekyllbot' > contributors_filtered.txt

cd ..
```

### 3. Name Processing and Deduplication
Process extracted contributors:
```python
# See extract_contributors.py for full implementation
def parse_name(full_name):
    parts = full_name.strip().split()
    if not parts:
        return '', ''
    if len(parts) == 1:
        return parts[0], ''  # Only first name
    first_name = parts[0]
    last_name = ' '.join(parts[1:])
    return first_name, last_name

# Deduplicate by lowercase email
seen_emails = set()
unique_contributors = []
for contributor in all_contributors:
    email_lower = contributor['email'].lower()
    if email_lower not in seen_emails:
        seen_emails.add(email_lower)
        unique_contributors.append(contributor)
```

### 4. Database Insertion
Insert into `people_unified` database:
```sql
-- Insert person (if not exists)
INSERT INTO people.people (first_name, last_name, source, tags, status)
VALUES ('{first_name}', '{last_name}', 'blog-scout', ARRAY['blogger'], 'new')
ON CONFLICT DO NOTHING
RETURNING id;

-- Get ID if conflict occurred
SELECT id FROM people.people 
WHERE first_name = '{first_name}' AND last_name = '{last_name}' AND source = 'blog-scout'
LIMIT 1;

-- Insert email
INSERT INTO people.emails (person_id, email, source)
VALUES ({person_id}, '{email}', 'blog-scout')
ON CONFLICT DO NOTHING;
```

## Results from Aug 26, 2026 Session
- **Repositories processed**: 11 (Strapi, Directus, Payload, Sanity, WinterCMS, Jekyll, Docusaurus, Hugo, FreshRSS, Plausible, Giscus)
- **Raw contributors extracted**: ~412
- **After bot filtering**: ~280
- **After name parsing/deduplication**: 111 unique, qualified prospects
- **Database records created**: 111 people records + 111 email records

## Key Learnings
1.  **Headless CMS repos yield highest quality leads** (Strapi, Directus, Payload)
2.  **Blog-adjacent tools** (FreshRSS, Plausible, Giscus) require additional filtering but yield engaged niche audiences
3.  **Static site generators** remain valuable but show lower yields than headless CMS platforms
4.  **Automated deduplication** is essential due to contributor overlap across repositories
5.  **Name parsing** must handle various cultural naming conventions (some contributors provide only first name)