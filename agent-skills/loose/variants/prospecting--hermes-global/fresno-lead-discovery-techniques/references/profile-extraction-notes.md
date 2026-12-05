# Session Notes: Fresno Healthcare Profile Extraction

## What Worked
### Accessible profile pages (Healthgrades, Vitals, ShareCare, Zocdoc, practice sites)
- Healthgrades profile pages return full `<title>` tag: `Dr. Cyndy Drake, DC - Chiropractor in Fresno, CA | Healthgrades`
- ShareCare pages contain plaintext phone numbers in HTML: `(559) 439-4904`
- Practice sites (fresno-dental.com) expose phone numbers in plaintext

### Blocked profile pages (403 on TopNPI.com)
- `topnpi.com` returns `403 Forbidden` (nginx) even with Chrome UA
- Fallback: use search-result description as evidence snippet and note the blocked URL

## Extraction Commands
```bash
curl -s -L --max-time 30 \
  -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" \
  -H "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8" \
  -H "Accept-Language: en-US,en;q=0.5" \
  "https://www.healthgrades.com/providers/cyndy-drake-3v9qb" \
  | grep -iE '(Dr\.?|Cyndy|Drake|Fresno|93710|phone)'

curl -s -L --max-time 30 \
  -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" \
  "https://www.sharecare.com/doctor/paul-schroeder-y932g" \
  | grep -oE '(\(559\)[ 0-9-]{7,15}|[0-9]{3}-[0-9]{3}-[0-9]{4}|Fresno, CA)'
```

## Candidate Extraction Notes
- Names often appear in `<title>` tag or meta description
- Phone numbers are often in plaintext in HTML, not JSON
- Address/city can be verified from meta tags or plaintext HTML
- For blocked sites (TopNPI), the search-result snippet may still contain the evidence snippet

## Key Pitfalls
- Do NOT rely on search-result snippets alone
- Do NOT include business-only names or role-based contacts
- Do NOT include candidates outside the six-city CA metro
- Do NOT include candidates without credentials or occupation evidence
- Do NOT include candidates from blocked sites unless the search-result snippet clearly verifies name + occupation + city

## Example Candidates Verified
- Dr. Cyndy Drake, DC — Chiropractor, Fresno, CA — https://www.healthgrades.com/providers/cyndy-drake-3v9qb
- Dr. Paul Schroeder, DC — Chiropractor, Fresno, CA — https://www.sharecare.com/doctor/paul-schroeder-y932g — phone (559) 439-4904
- Dr. Jack Ohanesian, DDS — Dentist, Fresno, CA — https://fresno-dental.com/ — phone 559-491-1780
- Dr. Marisol Lauri, OD — Optometrist, Fresno, CA — https://www.healthgrades.com/providers/marisol-lauri-uklkjb
- Dr. John Walter Arteaga, OD — Optometrist, Fresno, CA — https://www.vitals.com/doctors/john-arteaga-rux5ka
- Dr. Natalie Osayande, OD — Optometrist, Fresno, CA — https://www.zocdoc.com/doctor/natalie-osayande-od-581120
- Joyce Y Ezaki-Yamaguchi, MN — Registered Dietitian, Fresno, CA — https://www.topnpi.com/ca1962463497/dr-joyce-ezaki-yamaguchi (blocked, use snippet)
- Ryan Lee Burdick — Nurse Practitioner, Fresno, CA — https://www.vitals.com/doctors/ryan-burdick-z2t2z5
- Kimberly Durham, NP — Nurse Practitioner, Fresno, CA — https://www.healthgrades.com/providers/kimberly-durham-2wxgl
- Laurie Dahlberg, CPNP — Pediatric Nurse Practitioner, Fresno, CA — https://www.sharecare.com/doctor/laurie-dahlberg-ymmw2
- Flavio Gonzalez, FNP-C — Nurse Practitioner, Fresno, CA — https://www.bassmedicalgroup.com/doctors/flavio-gonzalez
- Gerardo R Lozano, MS, RD, CNSC — Registered Dietitian, Fresno, CA — https://www.linkedin.com/in/gerardo-lozano-ms-rd-cnsc-40898486

## Verification Checklist
- [ ] Individual name present (not business-only or role-based)
- [ ] Occupation/credentials present
- [ ] City/state matches {Fresno, Clovis, Madera, Visalia, Tulare, Hanford, CA}
- [ ] Phone extracted if publicly shown
- [ ] Source URL is direct profile page
- [ ] Evidence snippet from page or search-result snippet
- [ ] Candidate verified against at least 2 sources if possible