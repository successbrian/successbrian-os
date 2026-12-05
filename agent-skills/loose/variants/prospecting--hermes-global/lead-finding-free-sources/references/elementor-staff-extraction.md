# Elementor WordPress Staff Directory Extraction

## Pattern Summary
Many churches, synagogues, and non-profits use Elementor/WordPress to build
staff pages. The HTML structure is consistent:

```html
<h3><span style="color: #093863;">NAME</span></h3>
<p>
  <strong>ROLE</strong><br />
  <a href="mailto:EMAIL">Email</a><br />
  PHONE
</p>
```

Each staff member is in one self-contained block (no proximity guessing needed).

## Extraction Script

```python
import re, subprocess, os, json

html = """..."""  # raw HTML from curl -L -A "Mozilla/5.0" URL

name_pattern = re.compile(r'<h3[^>]*><span[^>]*>([A-Za-z ]+?)</span></h3>')
staff = []

for m in name_pattern.finditer(html):
    name = m.group(1).strip()
    if len(name.split()) < 2:
        continue  # skip titles, not actual names
    
    # Look in the ~500 chars after the name for email + role
    ctx = html[m.end():m.end()+500]
    email_m = re.search(r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', ctx)
    role_m = re.search(r'<strong>([^<]+)</strong>', ctx)
    
    if email_m and not email_m.group(1).startswith('info@'):
        email = email_m.group(1)
        role = role_m.group(1).strip() if role_m else ""
        staff.append({"name": name, "email": email, "role": role})
```

## Key Insight: Email ≠ Name
The email local part often does NOT match the staff member's name.
Example: name="Aviva Feiglin" → email="alupovitch@domain.org".
Always extract both independently from their HTML positions.

## Tested
- **Anshe Emet Synagogue (Chicago)** — 18 staff in 2 seconds (Jul 12, 2026)
- Site: `https://www.ansheemet.org/about/staff`
- Names: Mimi Weisberg, Chloe Bain, Yair Bernstein, Michelle Brown, etc.
- Emails: mweisberg@ansheemet.org, cbain@ansheemet.org, etc.
- Roles: Executive Director, Youth Coordinator, Director of Ritual Advancement, etc.

## How to Find Elementor Staff Pages
- Search: `site:.org "elementor" staff` + city
- Search: `site:.org "our team" mailto` + city
- Check view-source for `elementor-` CSS class prefixes
- Common paths: `/staff`, `/about/staff`, `/about/leadership`, `/about/our-staff`
- Non-Christian orgs (synagogues, mosques, temples) often have cleaner HTML
  than Christian churches that use JS-heavy site builders

## DB Insertion Pattern (Dual-Write)
```python
# ecosystem_central
env = os.environ.copy()
env['PGPASSWORD'] = 'Mem0ry_Wr1t3!2026'
safe_name = s["name"].replace("'", "''")
safe_email = s["email"].replace("'", "''")
sql = f"INSERT INTO lead_scraper.oliabo_leads (city,full_name,email,source,metadata,quality_score,status) VALUES ('chicago','{safe_name}','{safe_email}','{source_name}','{meta_escaped}',55,'new') ON CONFLICT (id) DO NOTHING;"

# people_unified
name_parts = s["name"].split(" ", 1)
fn = name_parts[0]; ln = name_parts[1] if len(name_parts) > 1 else ""
sql2 = f"INSERT INTO people.people (first_name,last_name,city,state,source,lead_score,occupation,tags,primary_email,extra_data) VALUES ('{fn}','{ln}','Chicago','IL','{source_name}',55,'{safe_role}',ARRAY['geo:chicago_25mi','church:{org}'],'{safe_email}','{extra}');"

# pipeline link (get person id first)
pid = subprocess.run(["psql","-h","/var/run/postgresql","-U","successbrian","-d","people_unified","-tA",
    "-c",f"SELECT id FROM people.people WHERE first_name='{fn}' AND last_name='{ln}' AND source='{source_name}';"],
    capture_output=True, text=True, timeout=10).stdout.strip()
if pid:
    subprocess.run(["psql","-h","/var/run/postgresql","-U","successbrian","-d","people_unified","-c",
        f"INSERT INTO people.pipelines (person_id,pipeline,status,city,state,country) VALUES ({pid},'oliabo_chicago','prospect','Chicago','IL','US') ON CONFLICT DO NOTHING;"])
```
