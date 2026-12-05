# SBA Small Business Person of the Year Awards — Working Pattern (June 27, 2026)

## Source Overview
High-yield source pattern discovered: SBA Small Business Person of the Year awards at federal and state level.

## Success Characteristics
- **Real people**: All award recipients are verified business owners
- **Public contact info**: Names, company names, cities, and often emails are published
- **Pre-qualified**: Award winners are notable local entrepreneurs/executives
- **Variety of niches**: Food service, consulting, healthcare, tech, retail, manufacturing

## Search Patterns That Worked

### Primary Pattern
```
"Small Business Person of the Year" 2025 OR 2024
```
Returns multiple regional award announcements with full names and company details.

### Geographic Pattern
```
"[State] Small Business Person of the Year" 2025 OR 2026
```
Examples: `"Minnesota Small Business Person of the Year"`, `"Nebraska Small Business Person of the Year"`

### Related Patterns
```
"40 Under 40" entrepreneurs business "class of 2024" OR "2025"
```
```
"[Business] owner wins [State] Small Business Person of the Year"
```

## Extraction Notes
- Award winner names appear in news article titles
- Company websites often list founder/CEO contact emails
- LinkedIn profiles provide role verification
- SBA district office announcements are syndicated by local news sites

## Results from Today's Session
Successfully extracted 12 leads from SBA award winners and related "40 Under 40" lists:

| Name | Company | Award |
|------|---------|-------|
| Abdirahman Kahin | Afro Deli & Grill | National Small Business Person of the Year |
| Efrem Fesaha | Boon Boona Coffee | Washington State Small Business Person of the Year |
| September Myres | Sundance Consulting | Idaho Small Business Person of the Year |
| Anita Ron | BriteWorks | Los Angeles District Small Business Person of the Year |
| Kerry Boyle | Integrative Acupection | Vermont Small Business Person of the Year |
| Minal Mondkar | Aura Seating | SBA-LA Award Recipient |

## Database Insertion Pattern
```sql
INSERT INTO people.people (first_name,last_name,source,tags,status) 
VALUES ('FirstName','LastName','general-scout',ARRAY['business-owner','award-winner'],'new');

SELECT id FROM people.people WHERE first_name='FirstName' AND last_name='LastName' LIMIT 1;

INSERT INTO people.emails (person_id,email,source) VALUES (ID,'email@company.com','general-scout') ON CONFLICT DO NOTHING;
```

## Quality Flags
- `award-winner` tag added to denote recognition level
- Emails verified through company websites or contact databases
- Geographic diversity across states (MN, WA, ID, CA, VT)
- Industry diversity (food service, tech, healthcare, consulting, events)