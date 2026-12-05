# General Scout Session Notes — June 27, 2026

## Successful Source Patterns (NEW)

### Pattern 1: Local News Awards Winners
High-yield pattern for finding entrepreneurs and business owners:
```
"40 under 40" [city] [year]
"Best of" [city] entrepreneurs [year]
```
**Results:** Found Frederick County Chamber youth entrepreneur Maddie Wojdan, small business owners from Duluth Best of the Best, Keren Hod (Forbes 30 Under 30), and local coaching professionals.

### Pattern 2: Business Coach Directories
LinkedIn and professional directories for entrepreneurs:
```
site:linkedin.com "business coach" "founder" contact
```
**Results:** Found Luke Peters (ApexCEO.co), Mark Siegel (Personal Mind Trainer), Scott Thurber (Vistage), Mary Edwards (Vistage Chair), Chelsea Wallace (Launch Copy Coach).

### Pattern 3: Chamber Member Announcements
Chambers often publish press releases announcing new members:
```
"chamber of commerce" "welcomes" "new member" entrepreneur 2025
```
**Results:** Found Maddie Wojdan (Shirt Pun) via Frederick County Chamber announcement.

### Pattern 4: Social Entrepreneurship Leaders
Nonprofit founders and social entrepreneurs:
```
"founder" "CEO" [organization] contact email
```
**Results:** Found Manny Ohonme (Samaritan's Feet International) via his nonprofit work.

### Pattern 5: Course Creator/Launch Coaches
Niche coaches serving entrepreneurs:
```
"course creator" "coaching program" "contact" entrepreneurs
```
**Results:** Found Chelsea Wallace (The Launch Copy Coach) serving coaches and course creators.

## Key Learnings

1. **LinkedIn profiles often expose contact emails** when searching for "coach" + "contact" combinations
2. **Local business awards are goldmines** - curated lists of real professionals with achievements
3. **Chamber press releases** are excellent sources for newly announced business owners
4. **Combined niche + location queries** work better than broad searches for quality leads
5. **Always verify with follow-up SELECT** when using psql RETURNING id

## Database Verification
After INSERT with explicit ID generation, always verify:
```sql
SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' ORDER BY id DESC LIMIT 1;
```

Then insert email separately to confirm both operations succeeded.