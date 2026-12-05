# Complete Working URL List — Fresno Wellness Professionals (Aug 22-23, 2026)

## High-Yield Team Pages (Multiple People Per URL)

### Blue Moon Yoga — 49 Instructor Names
URL: `https://www.bluemoonyogastudios.com/meet-the-team/`
Extraction: `grep -oP '<h3[^>]*>\s*[A-Z][a-z]+ [A-Z][a-z]+' | sed 's/<[^>]*>//g'`
General email: hello@bluemoonyogafresdo.com
Instructor names extracted: Ali Thurner, Ally Fitch, Amber Vasquez, Amna Khan, Anna Lieder,
  April Estrella, Ashley Foster, Becca Quist, Bekah Bergh, Brie Lopez, Bri Merrell, Britney Easton,
  Cami Gioffre, Carlos Diaz, Corie Wiggins, Chris Ray, Chrissy Gunn, Crystal Uyeno, Darrion Romero,
  Emily Edinborough, Emily Perez, Estevan Jimenez, Gigi Gainer, Jamie Faull, Jasmine Preciado,
  Jazmin Uribe, Jenna Padilla, Julie Valdez, Katie Kelly, Kat Spain, Kinsley Ovali, Kylie Garcia,
  Liz Carney, Liz Valdez, Macy Boman, Madison Bennett, Makenna Muir, Mani Guman, Mares Edmonson,
  Mike Easton, Molly Kaminski, Molly Oanian, Natan Ortiz, Nicole Ellis, Samatha Spitzer,
  Sara Rodriguez, Sierra Martinez, Sierra Tarango
Occupation: yoga instructor
Note: 8 instructors marked as NEW (not previously in DB)

### Legion Fitness Center — 9 Trainer Names
URL: `https://legion-fitnesscenter.com/trainers/`
Individual profile pages: /trainers/art-esparza, /trainers/marlon-sing,
  /trainers/cameron-scharnick, /trainers/elon-paige, /trainers/randy-hannah
Gym phone (shared): (559) 628-0043

| Name | Email | Phone | Notes |
|------|-------|-------|-------|
| Art Esparza | — | (559) 628-0043 | No email on profile |
| Marlon Sing | bigfishmarlon@yahoo.com | (559) 628-0043 | Email verified |
| Cameron Scharnick | cameron.scharnick@yahoo.com | (559) 696-5544 | Email + personal phone |
| Randy Hannah | — | (559) 628-0043 | No email |
| Elon Paige | — | (559) 628-0043 | No email |
| Damon Jimenez | — | (559) 628-0043 | No email |
| Grant Baker | — | (559) 628-0043 | No email |
| Ross Anderson | — | (559) 628-0043 | No email |
| Ryan Hioe | — | (559) 628-0043 | No email |

## Individual Practitioner Websites

| Name | Website | Email | Phone | Occupation | City |
|------|---------|-------|-------|------------|------|
| Jesse Pichardo | fresnofitnesstrainer.com | jesse@fresnofitnesstrainer.com | (559) 354-3190 | fitness trainer | Fresno |
| Camela McGrath | camelamcgrath.com | coach@camelamcgrath.com | — | brain health coach | Fresno |
| Kaleb Tatum | tatums-training.com | kalebtatum16@gmail.com | — | fitness trainer | Clovis |
| Dr. Mikell Parsons | naturalpathfresno.com | info@naturalpathfresno.com | (559) 447-1404 | chiropractor, nutritionist | Fresno |
| Diana Dixson | naturalpathfresno.com/staff | info@naturalpathfresno.com | (559) 447-1404 | chiropractic staff | Fresno |
| Claudia Anrig | naturalpathfresno.com/staff | info@naturalpathfresno.com | (559) 447-1404 | chiropractic staff | Fresno |
| Katherine Angle | naturalpathfresno.com/staff | info@naturalpathfresno.com | (559) 447-1404 | chiropractic staff | Fresno |
| Dr. Byron Reintjes, DDS | fresnofamilydental.com | (business filtered) | (559) 438-6684 | dentist | Fresno |
| Dr. Christopher Apuy | robertcapuyddsinc.com | apuydds@gmail.com | (559) 233-2688 | dentist | Fresno |
| Dr. Jeremy Grabe | smilefresno.com | (business filtered) | (559) 431-1400 | dentist | Fresno |
| Dr. Joseph Moss | smilefresno.com | (business filtered) | (559) 431-1400 | dentist | Fresno |
| Dr. Nooshin Julian | smilefresno.com | (business filtered) | (559) 431-1400 | dentist | Fresno |
| Annalisa Kryukov | massagetherapyfresno.com | amkryukov@gmail.com | (559) 425-9737 | massage therapist | Fresno |
| Jon Pinhorn | massagetherapyfresno.com | jonpinhorn.typedesign@gmail.com | — | massage therapist | Fresno |
| Dawna Lord | anewdawn.massagetherapy.com | — | (559) 260-0505 | massage therapist | Fresno |
| Dr. Manisha Mittal | mokshaholisticcenter.com | (business filtered) | (559) 900-4013 | wellness coach | Fresno |
| Dr. Edward Olff | blackstonecenter.com | (business filtered) | (559) 449-9777 | chiropractor | Fresno |
| Balli (Dr.) | preferredchirocenter.com | preferredchirocenter@gmail.com | — | chiropractor | Visalia |
| Vinson (Dr.) | preferredchirocenter.com | preferredchirocenter@gmail.com | — | chiropractor | Visalia |
| Janet Pemberton, RD | faynutrition.com | — | — | nutritionist | Fresno |
| Sandra Bausman | physicaltherapynearme.co | — | (559) 294-8112 | physical therapist | Fresno |
| Rhoda Tamondong Ewers | healthgrades.com/providers | — | (559) 439-7041 | physical therapist | Fresno |
| Elena Perez | (mapquest listing) | — | — | acupuncturist | Fresno |
| Johanna M Torres | yogchakra.com | — | (559) 600-4099 | acupuncturist | Fresno |
| Rophine Kenfack | umachealth.net | — | (559) 451-0131 | acupuncturist | Fresno |

## Email Filtering Rules Applied
Business/institutional emails filtered out from primary_email:
- info@naturalpathfresno.com (business)
- dds@smilefresno.com (business)
- schedulingcoordinator@fresnofamilydental.com (role-based)
- webmaster@mokshaholisticcenter.com (role-based)
- preferredchirocenter@gmail.com (shared business account)

Personal emails stored as primary_email:
- kalebtatum16@gmail.com
- bigfishmarlon@yahoo.com
- cameron.scharnick@yahoo.com
- jesse@fresnofitnesstrainer.com
- coach@camelamcgrath.com
- apuydds@gmail.com
- amkryukov@gmail.com
- jonpinhorn.typedesign@gmail.com

## Phone Extraction Pattern
```bash
# Extract Fresno 559 numbers from HTML
curl -sL --compressed -A "Mozilla/5.0" URL | grep -oP '559[-\s.]?\d{3}[-\s.]?\d{4}'
# Format: (559) XXX-XXXX
```

## Extraction Commands Used
```bash
# Names from h3 headers
grep -oP '<h3[^>]*>\s*[A-Z][a-z]+ [A-Z][a-z]+' | sed 's/<[^>]*>//g'

# Emails (filter business afterwards)
grep -oP '[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

# Phones (Fresno area code 559)
grep -oP '(559[-\s.]?\d{3}[-\s.]?\d{4}|\(?559\)\s*\d{3}[-\s.]?\d{4})'

# JSON-LD structured data
grep -oiP 'json-ld' 
```

## Database Insert Summary (Aug 22-23, 2026)

| Operation | Count | Notes |
|-----------|-------|-------|
| Leads discovered | 42 | Via web_search → curl extraction |
| Duplicates (existing in DB) | 14 | Already in people.people |
| New leads inserted | 28 | Into people.people |
| Phones stored | 27 | In people.phones |
| Pipeline links batch-inserted | 34 | For new + existing missing links |
| atlanta_search Fresno metro total | 24,226 | Was 24,198 before cycle |
