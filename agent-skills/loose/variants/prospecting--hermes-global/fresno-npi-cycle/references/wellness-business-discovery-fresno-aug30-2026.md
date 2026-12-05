# Wellness Business Lead Discovery Technique for Fresno Metro (Aug 30, 2026)

## Technique: Extracting Instructor/Staff Names from Wellness Websites

When researching wellness businesses (yoga studios, fitness centers, wellness coaches) for Oliabo event prospects in the Fresno metro area, look for "MEET THE TEAM", "OUR STAFF", "INSTRUCTORS", or similar sections on business websites.

### Discovery Process
1. Identify target wellness businesses in the metro area (Fresno, Clovis, Madera, Visalia, Tulare, Hanford)
2. Visit their websites and look for staff/team sections
3. Extract full names of instructors/coaches/staff
4. Insert as leads with appropriate occupation (e.g., 'Yoga Instructor', 'Fitness Coach')

### Example: Blue Moon Yoga & Wellness (Fresno)
- **Website**: https://bluemoonyogastudios.com/
- **Team Section**: "MEET THE" team page (found via navigation)
- **Instructors Found**:
  - Chrissy Gunn
  - Crystal (listed as "Instructor Crystal")
  - Har Dev Khalsa
  - Kylie Garcia
  - Bekah Bergh
  - Sara Rodriguez

### Insertion Pattern
```sql
INSERT INTO people.people (
    first_name, 
    last_name, 
    source, 
    city, 
    state, 
    lead_score, 
    occupation, 
    status, 
    extra_data, 
    created_date
) VALUES (
    'Chrissy', 
    'Gunn', 
    'atlanta_search', 
    'Fresno', 
    'CA', 
    55, 
    'Yoga Instructor', 
    'suspect', 
    '{"source_detail":"Blue Moon Yoga instructor"}'::jsonb, 
    NOW()
) ON CONFLICT DO NOTHING;
```

### Notes
- These are phone-only leads (status='suspect') requiring enrichment
- Use city='Fresno' to represent the broader metro area for wellness business discovery
- Verify names appear as actual instructors/staff (not just generic text)
- Limit to 2-3 leads per business to avoid flooding single sources
- This technique complements NPI-based discovery by capturing wellness professionals who may not be licensed healthcare providers