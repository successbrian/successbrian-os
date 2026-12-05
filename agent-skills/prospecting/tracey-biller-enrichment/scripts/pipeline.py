#!/usr/bin/env python3
"""
Tracey Biller Enrichment Pipeline — Full enrichment for tracey_biller leads.

TWO PATHS:
  PATH A (has email) → Holehe → Maigret → SearXNG → Social bios → Scoring
  PATH B (phone only) → Reverse lookup (Spokeo/That's Them) → if email found → PATH A

Steps:
  1. Enrichment scan  — summarize current state
  2. MSV inject     — feed phone-only leads into Gamma's scraper pipeline
  3. Reverse lookup  — That's Them / Spokeo: name → email for MSV misses
  4. Holehe           — check email registrations on 120+ services
  5. Maigret          — discover social handles from emails
  6. SearXNG          — web search for additional context
  7. Social bios      — pull bios from discovered social profiles
  8. Lead scoring     — score 00-99 based on enrichment completeness

PATH A (has email): MSV → Holehe → Maigret → SearXNG → Bios → Scoring
PATH B (phone only): MSV (might find email!) → Reverse lookup → if email → Path A
PATH C (neither): MSV → if phone found → Path B

Usage:
  python3 pipeline.py --source tracey_biller:hawaii --limit 50
  python3 pipeline.py --source tracey_biller:hawaii --limit 20 --step reverse
  python3 pipeline.py --source tracey_biller:hawaii --step scan
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import re
import urllib.request
import urllib.parse
from datetime import datetime

# ── DB Config ────────────────────────────────────────────────────────────────
DB_NAME = "people_unified"
DB_USER = "successbrian"
DB_HOST = "/var/run/postgresql"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

def sql(query, fetch=True):
    """Run SQL query via psql over Unix socket. Returns list of list rows."""
    cmd = ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME, "-t", "--csv", "-c", query]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            print(f"  [DB ERROR] {r.stderr.strip()[:200]}")
            return []
        if not fetch or not r.stdout.strip():
            return []
        rows = []
        for line in r.stdout.strip().split("\n"):
            if line.strip():
                parts = []
                current = ""
                in_quotes = False
                for ch in line:
                    if ch == '"':
                        in_quotes = not in_quotes
                    elif ch == ',' and not in_quotes:
                        parts.append(current.strip().strip('"'))
                        current = ""
                    else:
                        current += ch
                parts.append(current.strip().strip('"'))
                rows.append(parts)
        return rows
    except subprocess.TimeoutExpired:
        print("  [DB TIMEOUT]")
        return []
    except Exception as e:
        print(f"  [DB ERROR] {e}")
        return []

def sql_exec(query):
    """Execute non-returning SQL."""
    cmd = ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", DB_NAME, "-c", query]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return r.returncode == 0
    except:
        return False

# ── Step 0: Scan ─────────────────────────────────────────────────────────
def step_scan(source_filter, limit=0):
    """Print current enrichment state without making changes."""
    print(f"\n{'='*60}")
    print(f"STEP 0: Enrichment Scan — {source_filter}")
    print(f"{'='*60}")

    rows = sql(f"""
        SELECT
            COUNT(*) as total,
            COUNT(*) FILTER (WHERE primary_email IS NOT NULL) as has_email,
            COUNT(*) FILTER (WHERE EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)) as has_phone,
            COUNT(*) FILTER (WHERE primary_email IS NOT NULL AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)) as has_both,
            COUNT(*) FILTER (WHERE primary_email IS NULL AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)) as phone_only_no_email,
            COUNT(*) FILTER (WHERE primary_email IS NULL AND NOT EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)) as neither,
            COUNT(*) FILTER (WHERE msv_date IS NOT NULL) as msv_done,
            COUNT(*) FILTER (WHERE maigret_date IS NOT NULL) as maigret_done,
            COUNT(*) FILTER (WHERE searxng_date IS NOT NULL) as searxng_done,
            COUNT(*) FILTER (WHERE lead_score IS NOT NULL) as scored,
            COUNT(*) FILTER (WHERE extra_data IS NOT NULL AND extra_data::text LIKE '%holehe%') as holehe_done
        FROM people.people p WHERE source = '{source_filter}'
    """)

    if rows:
        r = rows[0]
        print(f"\n  Total:      {r[0]}")
        print(f"  Has email:  {r[1]}")
        print(f"  Has phone:  {r[2]}")
        print(f"  Has both:   {r[3]}")
        print(f"  Phone only: {r[4]}  ← need reverse lookup for email")
        print(f"  Neither:    {r[5]}  ← need MSV first")
        print(f"\n  MSV done:    {r[6]}")
        print(f"  Holehe done: {r[10]}")
        print(f"  Maigret:     {r[7]}")
        print(f"  SearXNG:     {r[8]}")
        print(f"  Scored:      {r[9]}")

    # Score distribution
    scores = sql(f"""
        SELECT lead_score, COUNT(*) FROM people.people
        WHERE source = '{source_filter}' AND lead_score IS NOT NULL
        GROUP BY lead_score ORDER BY lead_score
    """)
    if scores:
        print(f"\n  Score distribution:")
        for s in scores:
            bar = "█" * (int(s[1]) // 200 + 1)
            print(f"    {s[0]:>3}: {int(s[1]):>5} {bar}")

    # Phone samples (to verify data quality)
    phones = sql(f"""
        SELECT p.id, p.first_name, p.last_name, ph.phone, p.primary_email
        FROM people.people p
        JOIN people.phones ph ON ph.person_id = p.id
        WHERE p.source = '{source_filter}' AND p.primary_email IS NULL
        LIMIT 3
    """)
    if phones:
        print(f"\n  Sample phone-only leads:")
        for ph in phones:
            print(f"    {ph[1]} {ph[2]} | phone: {ph[3]} | email: {ph[4] or '—'}")

    return 0

# ── Step 1: MSV Trigger ──────────────────────────────────────────────────
def step_msv(source_filter, limit):
    """Queue leads for MSV pipeline — both phone-only and neither."""
    print(f"\n{'='*60}")
    print(f"STEP 1: MSV Trigger — queuing {limit} leads for MSV (phone + email lookup)")
    print(f"{'='*60}")

    # Phone-only leads (have phone in table but MSV might find email)
    phone_only = sql(f"""
        SELECT COUNT(*) FROM people.people p
        WHERE source = '{source_filter}'
          AND msv_date IS NULL
          AND primary_email IS NULL
          AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
    """)
    phone_count = int(phone_only[0][0]) if phone_only else 0

    # Neither leads (no phone, no email)
    neither = sql(f"""
        SELECT COUNT(*) FROM people.people p
        WHERE source = '{source_filter}'
          AND msv_date IS NULL
          AND NOT EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
    """)
    neither_count = int(neither[0][0]) if neither else 0

    pending = phone_count + neither_count
    print(f"  Phone-only pending MSV (looking for email): {phone_count}")
    print(f"  Neither pending MSV (looking for phone+email): {neither_count}")
    print(f"  Total pending: {pending}")

    if pending == 0:
        print("  [SKIP] No leads need MSV.")
        return 0

    actual = min(limit, pending)
    sql_exec(f"""
        UPDATE people.people SET msv_date = NOW()
        WHERE id IN (
            SELECT id FROM people.people p
            WHERE source = '{source_filter}'
              AND msv_date IS NULL
              AND primary_email IS NULL
            LIMIT {actual}
        )
    """)
    print(f"  ✅ {actual} leads queued for MSV (will search for email + phone)")
    return actual

def _psql_eco(query):
    """Execute SQL on ecosystem_central database via psql."""
    cmd = ["psql", "-h", DB_HOST, "-U", DB_USER, "-d", "ecosystem_central", "-c", query]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return r.returncode == 0
    except:
        return False

# ── Step 2: MSV Pipeline Inject ──────────────────────────────────────────
def step_msv_inject(source_filter, limit):
    """Inject phone-only leads into MSV pipeline (ecosystem_central.lead_scraper.people_discovery)
    so Gamma's scraper fleet finds emails for them."""
    print(f"\n{'='*60}")
    print(f"STEP 2: MSV Pipeline Inject — feeding phone-only leads to Gamma scrapers")
    print(f"{'='*60}")

    rows = sql(f"""
        SELECT p.id, p.first_name, p.last_name, p.city, p.state,
               (SELECT ph.phone FROM people.phones ph WHERE ph.person_id = p.id LIMIT 1) as phone
        FROM people.people p
        WHERE p.source = '{source_filter}'
          AND p.primary_email IS NULL
          AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
          AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
        LIMIT {limit}
    """)

    if not rows:
        print("  [SKIP] No phone-only leads to inject.")
        return 0

    injected = 0
    for row in rows:
        person_id, fn, ln, city, state, phone = row[0], row[1], row[2], (row[3] or ""), (row[4] or "HI"), (row[5] or "")
        full_name = f"{fn} {ln}"
        fn_e = fn.replace("'", "''"); ln_e = ln.replace("'", "''")
        name_e = full_name.replace("'", "''"); city_e = city.replace("'", "''")

        ok = _psql_eco(f"""
            INSERT INTO lead_scraper.people_discovery
                (full_name, first_name, last_name, context_type, source_url, city, state, phone, enrichment_status, enrichment_attempts)
            SELECT '{name_e}', '{fn_e}', '{ln_e}', 'tracey_biller',
                   'people_unified_id={person_id}', '{city_e}', '{state}',
                   '{phone}', 'pending', 0
            WHERE NOT EXISTS (
                SELECT 1 FROM lead_scraper.people_discovery
                WHERE source_url = 'people_unified_id={person_id}'
            )
        """)
        if ok:
            injected += 1

    print(f"  ✅ {injected} leads injected into MSV pipeline (Gamma will scrape for emails)")
    return injected

# ── Step 3: Reverse Lookup (That's Them) ─────────────────────────────────
def step_reverse(source_filter, limit):
    """Reverse lookup: search That's Them by name to find email + phone for phone-only leads."""
    print(f"\n{'='*60}")
    print(f"STEP 2: Reverse Lookup — name → email (That's Them / Spokeo)")
    print(f"{'='*60}")

    # Get phone-only leads (have phone in phones table, no primary_email) that haven't been reversed
    rows = sql(f"""
        SELECT DISTINCT p.id, p.first_name, p.last_name, p.city, p.state
        FROM people.people p
        WHERE p.source = '{source_filter}'
          AND p.primary_email IS NULL
          AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
          AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
          AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%reverse_lookup%')
        LIMIT {limit}
    """)

    if not rows:
        print("  [SKIP] No phone-only leads pending reverse lookup.")
        return 0

    found_email = 0
    checked = 0

    for row in rows:
        person_id, fn, ln, city, state = row[0], row[1], row[2], (row[3] or ""), (row[4] or "")
        name_key = f"{fn.lower()}-{ln.lower()}"
        print(f"  {fn} {ln} ({city or '?'}, {state or '?'})", end="")

        # ── Try That's Them first ──
        email_found = None
        phone_found = None
        address_found = None

        try:
            url = f"https://thatsthem.com/name/{urllib.parse.quote(name_key)}"
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                html = resp.read().decode('utf-8', errors='replace')

            # Parse JSON-LD for Person data
            for match in re.finditer(
                r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
                html, re.DOTALL
            ):
                try:
                    data = json.loads(match.group(1))
                    if isinstance(data, dict) and data.get("@type") == "Person":
                        # Check for email
                        emails_data = data.get("email", [])
                        if isinstance(emails_data, list) and emails_data:
                            email_found = emails_data[0]
                        elif isinstance(emails_data, str):
                            email_found = emails_data
                        # Check for telephone
                        tel = data.get("telephone", "")
                        if tel:
                            phone_found = tel
                        # Check address
                        addr = data.get("address", {})
                        if isinstance(addr, dict):
                            street = addr.get("streetAddress", "")
                            city_a = addr.get("addressLocality", "")
                            state_a = addr.get("addressRegion", "")
                            if street:
                                address_found = f"{street}, {city_a}, {state_a}"
                except:
                    pass

            # If no JSON-LD email, try scraping email from page text
            if not email_found:
                emails_in_page = re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', html)
                # Filter out common false positives
                real_emails = [e for e in emails_in_page if not any(
                    x in e.lower() for x in ['example.com', 'domain.com', 'sample.com', 'email.com']
                )]
                if real_emails:
                    # Check for name match in surrounding text
                    for e in real_emails[:3]:
                        name_parts = f"{fn.lower()} {ln.lower()}"
                        context_idx = max(0, html.lower().find(e) - 200)
                        context = html[context_idx:context_idx+400].lower()
                        if fn.lower() in context and ln.lower() in context:
                            email_found = e
                            break

        except Exception as e:
            print(f"  [That's Them error: {str(e)[:30]}]", end="")

        # ── Try Spokeo if That's Them didn't find email ──
        if not email_found:
            try:
                url = f"https://www.spokeo.com/{name_key}"
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=20) as resp:
                    html = resp.read().decode('utf-8', errors='replace')

                if 'captcha' not in html.lower() and 'cf-browser' not in html.lower():
                    # Extract phone from FAQ text
                    phones_found = re.findall(r'phone number is ([^.<\"]+)', html)
                    if phones_found and not phone_found:
                        phone_found = phones_found[0].strip()

                    # Extract email from page
                    emails_in_page = re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', html)
                    real_emails = [e for e in emails_in_page if not any(
                        x in e.lower() for x in ['example.com', 'domain.com']
                    )]
                    if real_emails:
                        for e in real_emails[:3]:
                            if fn.lower() in html.lower()[:html.lower().find(e)+200]:
                                email_found = e
                                break
            except Exception as e:
                pass  # Spokeo failed, that's OK

        # ── Store results ──
        if email_found or phone_found or address_found:
            updates = []
            if email_found:
                email_clean = email_found.strip().strip('"').strip("'")
                updates.append(f"primary_email = '{email_clean.replace(chr(39), chr(39)*2)}'")
                # Also insert into emails table
                sql_exec(f"""
                    INSERT INTO people.emails (person_id, email, source, verified)
                    VALUES ({person_id}, '{email_clean.replace(chr(39), chr(39)*2)}', 'reverse_lookup', false)
                    ON CONFLICT DO NOTHING
                """)
                found_email += 1

            if phone_found and not phone_found.startswith("("):
                phone_clean = re.sub(r'[^\d]', '', phone_found)
                if len(phone_clean) >= 10:
                    updates.append(f"msv_result = 'reverse_lookup'")

            reverse_note = {
                "reverse_lookup": datetime.now().isoformat(),
                "email_found": bool(email_found),
                "phone_found": bool(phone_found),
                "address_found": bool(address_found)
            }
            rev_json = json.dumps(reverse_note).replace("'", "''")
            updates.append(f"extra_data = COALESCE(extra_data, '{{}}'::jsonb) || '{rev_json}'::jsonb")

            if updates:
                sql_exec(f"UPDATE people.people SET {', '.join(updates)} WHERE id = {person_id}")

            status = []
            if email_found: status.append("email✅")
            if phone_found: status.append("phone🔄")
            print(f" → {' '.join(status)}")
        else:
            # Mark as checked even if nothing found
            rev_json = json.dumps({"reverse_lookup": datetime.now().isoformat(), "email_found": False}).replace("'", "''")
            sql_exec(f"""
                UPDATE people.people SET
                    extra_data = COALESCE(extra_data, '{{}}'::jsonb) || '{rev_json}'::jsonb
                WHERE id = {person_id}
            """)
            print(" → nothing found")

        checked += 1

    print(f"  ✅ Reverse lookup: {checked} checked, {found_email} emails found")
    return checked

# ── Step 3: Holehe ────────────────────────────────────────────────────────
def step_holehe(source_filter, limit):
    """Run holehe on emails that haven't been checked."""
    print(f"\n{'='*60}")
    print(f"STEP 3: Holehe — email service registration check")
    print(f"{'='*60}")

    rows = sql(f"""
        SELECT p.id, p.primary_email
        FROM people.people p
        WHERE p.source = '{source_filter}'
          AND p.primary_email IS NOT NULL
          AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%holehe_checked%')
        LIMIT {limit}
    """)

    if not rows:
        print("  [SKIP] No emails pending holehe check.")
        return 0

    checked = 0
    for row in rows:
        person_id, email = row[0], row[1]
        print(f"  Checking: {email}", end="")

        try:
            r = subprocess.run(
                ["holehe", email, "--only-used", "--no-color"],
                capture_output=True, text=True, timeout=30
            )
            output = r.stdout + r.stderr
            services = []
            for line in output.split("\n"):
                if "[+]" in line:
                    svc = line.split("[+]")[-1].strip().split()[0] if line.split("[+]")[-1].strip() else ""
                    if svc:
                        services.append(svc)

            holehe_data = json.dumps({"holehe_checked": datetime.now().isoformat(), "holehe_services": services}).replace("'", "''")
            sql_exec(f"""
                UPDATE people.people
                SET extra_data = COALESCE(extra_data, '{{}}'::jsonb) || '{holehe_data}'::jsonb
                WHERE id = {person_id}
            """)
            print(f" → {len(services)} services" if services else " → no matches")
            checked += 1
        except subprocess.TimeoutExpired:
            print(" [TIMEOUT]")
        except Exception as e:
            print(f" [ERROR {str(e)[:20]}]")

    print(f"  ✅ Holehe: {checked} checked")
    return checked

# ── Step 4: Maigret ──────────────────────────────────────────────────────
def _maigret_cmd_env():
    """
    Build the environment for running maigret.

    The installed maigret 0.6.0 lives in the REAL user's python3.12 user
    site-packages (/home/successbrian/.local/lib/python3.12/site-packages).
    Its console script shebang is #!/usr/bin/python3 and pip installed it as
    --user, so the module is only importable when HOME=/home/successbrian.
    Worker profiles redirect HOME to their own profile dir, which makes the
    module unresolvable; force the real home so the binary actually runs.
    """
    env = dict(os.environ)
    env["HOME"] = "/home/successbrian"
    return env


def _maigret_binary():
    """
    Locate the maigret binary the pipeline shells out to.

    Prefer the one on PATH (which the pipeline historically resolved), then
    fall back to the known user install. Both point at the same 0.6.0 build.
    """
    on_path = shutil.which("maigret")
    if on_path:
        return on_path
    fallback = "/home/successbrian/.local/bin/maigret"
    if os.path.exists(fallback):
        return fallback
    return "maigret"


def step_maigret(source_filter, limit):
    """Run maigret social handle discovery on emails."""
    print(f"\n{'='*60}")
    print(f"STEP 4: Maigret — social handle discovery")
    print(f"{'='*60}")

    rows = sql(f"""
        SELECT p.id, p.primary_email
        FROM people.people p
        WHERE p.source = '{source_filter}'
          AND p.primary_email IS NOT NULL
          AND p.maigret_date IS NULL
        LIMIT {limit}
    """)

    if not rows:
        print("  [SKIP] No emails pending maigret.")
        return 0

    maigret_bin = _maigret_binary()
    env = _maigret_cmd_env()
    out_dir = tempfile.mkdtemp(prefix="maigret_pipeline_")
    checked = 0
    for row in rows:
        person_id, email = row[0], row[1]
        username = email.split("@")[0]
        print(f"  {email} → @{username}", end="")

        try:
            # maigret 0.6.0: bare --json is invalid (exits 2); must use
            # -J simple which writes a JSON report FILE, not stdout.
            # --top-sites 50 --no-recursion matches the skill's canonical
            # invocation (SKILL.md / maigret_discovery.py) and keeps batch
            # runtime sane (full 500-site scan takes ~100s/lead).
            r = subprocess.run(
                [maigret_bin, username, "-J", "simple", "-fo", out_dir,
                 "--top-sites", "50", "--no-recursion",
                 "--timeout", "10", "--retries", "1", "-n", "5",
                 "--no-color", "--no-progressbar"],
                capture_output=True, text=True, timeout=120, env=env
            )

            # Parse the JSON report file (only CLAIMED sites are included).
            sites_found = []
            report_file = os.path.join(out_dir, f"report_{username}_simple.json")
            if os.path.exists(report_file):
                try:
                    with open(report_file) as f:
                        data = json.load(f)
                    if isinstance(data, dict):
                        for site, info in data.items():
                            if not isinstance(info, dict):
                                continue
                            status = info.get("status")
                            status_str = ""
                            if isinstance(status, dict):
                                status_str = str(status.get("status", ""))
                            elif isinstance(status, str):
                                status_str = status
                            if "claimed" not in status_str.lower():
                                continue
                            url = info.get("url_user") or ""
                            handle = info.get("username") or username
                            sites_found.append({
                                "site": site,
                                "url": url,
                                "handle": handle,
                            })
                except Exception as e:
                    print(f" [PARSE ERR {str(e)[:20]}]", end="")

            # Fallback: parse '[+] Site: url' human-readable lines.
            if not sites_found:
                for line in r.stdout.split("\n"):
                    if "[+]" in line and ":" in line:
                        rest = line.split("[+]", 1)[1].strip()
                        if ":" in rest:
                            site_name = rest.split(":", 1)[0].strip()
                            url = rest.split(":", 1)[1].strip()
                            if site_name and len(site_name) < 50:
                                sites_found.append({
                                    "site": site_name,
                                    "url": url,
                                    "handle": username,
                                })

            # Deduplicate by site name (keep first occurrence).
            seen = set()
            unique_sites = []
            for s in sites_found:
                key = s["site"].lower()
                if key not in seen:
                    seen.add(key)
                    unique_sites.append(s)
            sites_found = unique_sites

            maigret_result = json.dumps([s["site"] for s in sites_found[:10]])
            sql_exec(f"""
                UPDATE people.people
                SET maigret_date = NOW(), maigret_result = '{maigret_result.replace(chr(39), chr(39)*2)}'
                WHERE id = {person_id}
            """)

            # Insert into social_profiles (columns: person_id, platform,
            # profile_url, handle, username — there is NO 'url'/'source' col).
            inserted = 0
            for s in sites_found[:5]:
                platform = s["site"].split(".")[0] if "." in s["site"] else s["site"]
                platform = platform[:30].replace("'", "''")
                profile_url = (s["url"] or f"https://{s['site']}/{username}")[:500].replace("'", "''")
                handle = (s["handle"] or username)[:100].replace("'", "''")
                exists = sql(f"""
                    SELECT COUNT(*) FROM people.social_profiles
                    WHERE person_id = {person_id} AND platform = '{platform}'
                """)
                if exists and exists[0] and int(exists[0][0]) > 0:
                    continue
                ok = sql_exec(f"""
                    INSERT INTO people.social_profiles (person_id, platform, profile_url, handle, username)
                    VALUES ({person_id}, '{platform}', '{profile_url}', '{handle}', '{handle}')
                """)
                if ok:
                    inserted += 1

            print(f" → {len(sites_found)} sites (+{inserted} profiles)" if sites_found else " → none")
            checked += 1
        except subprocess.TimeoutExpired:
            print(" [TIMEOUT]")
        except Exception as e:
            print(f" [ERROR {str(e)[:20]}]")

    shutil.rmtree(out_dir, ignore_errors=True)
    print(f"  ✅ Maigret: {checked} checked")
    return checked

# ── Step 5: SearXNG ──────────────────────────────────────────────────────
def step_searxng(source_filter, limit):
    """Web search enrichment via SearXNG."""
    print(f"\n{'='*60}")
    print(f"STEP 5: SearXNG — web search enrichment")
    print(f"{'='*60}")

    rows = sql(f"""
        SELECT p.id, p.first_name, p.last_name, p.city, p.state
        FROM people.people p
        WHERE p.source = '{source_filter}'
          AND p.searxng_date IS NULL
          AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
        LIMIT {limit}
    """)

    if not rows:
        print("  [SKIP] No leads pending SearXNG.")
        return 0

    SEARXNG = "http://100.118.196.66:8888/search"
    checked = 0

    for row in rows:
        person_id, fn, ln, city, state = row[0], row[1], row[2], (row[3] or ""), (row[4] or "")
        query = f"{fn} {ln}"
        if city: query += f" {city}"

        print(f"  {query}", end="")

        try:
            params = urllib.parse.urlencode({"q": query, "format": "json", "language": "en"})
            req = urllib.request.Request(f"{SEARXNG}?{params}")
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())

            results = data.get("results", [])
            snippets = [r.get("content", "")[:200] for r in results[:5] if r.get("content")]
            urls = [r.get("url", "") for r in results[:5] if r.get("url")]

            result_data = json.dumps({"count": len(results), "snippets": snippets, "urls": urls}).replace("'", "''")
            sql_exec(f"""
                UPDATE people.people
                SET searxng_date = NOW(), searxng_result = '{result_data}'
                WHERE id = {person_id}
            """)
            print(f" → {len(results)} results")
            checked += 1
        except Exception as e:
            print(f" [ERROR {str(e)[:20]}]")

    print(f"  ✅ SearXNG: {checked} checked")
    return checked

# ── Step 6: Social Bios ──────────────────────────────────────────────────
def step_bios(source_filter, limit):
    """Find bio info from discovered social profiles."""
    print(f"\n{'='*60}")
    print(f"STEP 6: Social Bios — searching for profile bios")
    print(f"{'='*60}")

    rows = sql(f"""
        SELECT sp.id, sp.person_id, sp.platform, sp.username
        FROM people.social_profiles sp
        JOIN people.people p ON p.id = sp.person_id
        WHERE p.source = '{source_filter}'
          AND NOT EXISTS (SELECT 1 FROM people.bios b WHERE b.person_id = sp.person_id)
        LIMIT {limit}
    """)

    if not rows:
        print("  [SKIP] No social profiles pending bio lookup.")
        return 0

    SEARXNG = "http://100.118.196.66:8888/search"
    checked = 0

    for row in rows:
        sp_id, person_id, platform, username = row
        print(f"  {platform}: @{username}", end="")

        try:
            params = urllib.parse.urlencode({"q": f"{username} {platform}", "format": "json"})
            req = urllib.request.Request(f"{SEARXNG}?{params}")
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())

            bio_text = ""
            for r in data.get("results", [])[:5]:
                content = r.get("content", "")
                if content and len(content) > len(bio_text):
                    bio_text = content

            if bio_text:
                bio_escaped = bio_text[:500].replace("'", "''")
                sql_exec(f"""
                    INSERT INTO people.bios (person_id, bio_source, bio, discovered_at)
                    VALUES ({person_id}, '{platform}_search', '{bio_escaped}', NOW())
                """)
                print(f" → bio ({len(bio_text)} chars)")
            else:
                print(" → no bio")
            checked += 1
        except Exception as e:
            print(f" [ERROR {str(e)[:20]}]")

    print(f"  ✅ Social bios: {checked} checked")
    return checked

# ── Step 7: Lead Scoring ─────────────────────────────────────────────────
def step_scoring(source_filter, limit):
    """Score leads 00-99 based on enrichment completeness."""
    print(f"\n{'='*60}")
    print(f"STEP 7: Lead Scoring — 00-99")
    print(f"{'='*60}")

    rows = sql(f"""
        SELECT p.id,
               CASE WHEN p.primary_email IS NOT NULL THEN 1 ELSE 0 END as has_email,
               CASE WHEN EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id) THEN 1 ELSE 0 END as has_phone,
               CASE WHEN EXISTS (SELECT 1 FROM people.social_profiles sp WHERE sp.person_id = p.id) THEN 1 ELSE 0 END as has_social,
               CASE WHEN p.msv_date IS NOT NULL THEN 1 ELSE 0 END as has_msv,
               CASE WHEN p.maigret_date IS NOT NULL THEN 1 ELSE 0 END as has_maigret,
               CASE WHEN p.searxng_date IS NOT NULL THEN 1 ELSE 0 END as has_searxng,
               CASE WHEN p.extra_data IS NOT NULL AND p.extra_data::text LIKE '%holehe%' THEN 1 ELSE 0 END as has_holehe,
               CASE WHEN p.extra_data IS NOT NULL AND p.extra_data::text LIKE '%reverse_lookup%' THEN 1 ELSE 0 END as has_reverse
        FROM people.people p
        WHERE p.source = '{source_filter}'
          AND p.lead_score < 50
        LIMIT {limit}
    """)

    if not rows:
        print("  [SKIP] All leads scored 50+.")
        return 0

    scored = 0
    for row in rows:
        person_id = row[0]
        has_email = int(row[1]); has_phone = int(row[2]); has_social = int(row[3])
        has_msv = int(row[4]); has_maigret = int(row[5]); has_searxng = int(row[6])
        has_holehe = int(row[7]); has_reverse = int(row[8])

        # Scoring formula (00-99)
        # Email:          +20
        # Phone:          +20
        # Social profile: +15
        # MSV verified:   +10
        # Maigret done:   +10
        # SearXNG done:   +5
        # Holehe done:    +5
        # Reverse lookup: +5
        # Email+Phone:    +10 bonus
        # 3+ data points: +4 bonus

        score = 0
        breakdown = []

        if has_email: score += 20; breakdown.append("email+20")
        if has_phone: score += 20; breakdown.append("phone+20")
        if has_social: score += 15; breakdown.append("social+15")
        if has_msv: score += 10; breakdown.append("msv+10")
        if has_maigret: score += 10; breakdown.append("maigret+10")
        if has_searxng: score += 5; breakdown.append("searxng+5")
        if has_holehe: score += 5; breakdown.append("holehe+5")
        if has_reverse: score += 5; breakdown.append("reverse+5")

        data_points = sum([has_email, has_phone, has_social, has_msv, has_maigret, has_searxng, has_holehe, has_reverse])
        if has_email and has_phone: score += 10; breakdown.append("both+10")
        if data_points >= 3: score += 4; breakdown.append("diversity+4")

        score = min(score, 99)

        scoring_json = json.dumps(breakdown).replace("'", "''")
        sql_exec(f"""
            UPDATE people.people
            SET lead_score = {score},
                extra_data = COALESCE(extra_data, '{{}}'::jsonb) || '{{"scoring": {json.dumps(breakdown)}}}'::jsonb
            WHERE id = {person_id}
        """)
        scored += 1

    print(f"  ✅ Scored {scored} leads")

    # Score distribution
    dist = sql(f"""
        SELECT
            COUNT(*) FILTER (WHERE lead_score >= 80) as hot,
            COUNT(*) FILTER (WHERE lead_score >= 50 AND lead_score < 80) as warm,
            COUNT(*) FILTER (WHERE lead_score >= 20 AND lead_score < 50) as cool,
            COUNT(*) FILTER (WHERE lead_score < 20 AND lead_score >= 0) as cold,
            COUNT(*) FILTER (WHERE lead_score IS NULL) as unscored
        FROM people.people WHERE source = '{source_filter}'
    """)
    if dist:
        d = dist[0]
        print(f"\n  ── Distribution for {source_filter} ──")
        print(f"  🔥 Hot  (80-99): {d[0]}")
        print(f"  💛 Warm (50-79): {d[1]}")
        print(f"  💙 Cool (20-49): {d[2]}")
        print(f"  🧊 Cold (0-19):  {d[3]}")
        print(f"  Unscored:        {d[4]}")

    return scored

# ── Main ──────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Tracey Biller Full Enrichment Pipeline")
    parser.add_argument("--source", default="tracey_biller:hawaii")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--step", default="all",
        choices=["all", "scan", "msv", "msv_inject", "reverse", "holehe", "maigret", "searxng", "bios", "scoring"])
    parser.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()

    print(f"\n{'#'*60}")
    print(f"# Tracey Biller Enrichment Pipeline")
    print(f"# Source: {args.source} | Batch: {args.limit} | Dry: {args.dry_run}")
    print(f"{'#'*60}")

    if args.dry_run and args.step != "scan":
        print("  [Dry run — showing stats only]")
        step_scan(args.source)
        return

    step_order = ["scan", "msv", "msv_inject", "reverse", "holehe", "maigret", "searxng", "bios", "scoring"]
    if args.step != "all":
        step_order = [args.step]

    results = {}
    for step in step_order:
        start = time.time()
        fn = {
            "scan": step_scan,
            "msv": step_msv,
            "msv_inject": step_msv_inject,
            "reverse": step_reverse,
            "holehe": step_holehe,
            "maigret": step_maigret,
            "searxng": step_searxng,
            "bios": step_bios,
            "scoring": step_scoring,
        }[step]
        count = fn(args.source, args.limit)
        elapsed = time.time() - start
        results[step] = {"processed": count, "time": f"{elapsed:.1f}s"}
        print(f"  ⏱ {elapsed:.1f}s\n")

    print(f"\n{'='*60}")
    print("PIPELINE SUMMARY")
    print(f"{'='*60}")
    for step, info in results.items():
        print(f"  {step:10s}: {info['processed']:>4d} ({info['time']})")

    if "scoring" in results:
        final = sql(f"""
            SELECT
                COUNT(*) FILTER (WHERE lead_score >= 80) as hot,
                COUNT(*) FILTER (WHERE lead_score >= 50 AND lead_score < 80) as warm,
                COUNT(*) FILTER (WHERE lead_score >= 20 AND lead_score < 50) as cool,
                COUNT(*) FILTER (WHERE lead_score < 20) as cold,
                COUNT(*) FILTER (WHERE lead_score IS NULL) as unscored
            FROM people.people WHERE source = '{args.source}'
        """)
        if final:
            f = final[0]
            print(f"\n  Final: 🔥{f[0]} 💛{f[1]} 💙{f[2]} 🧊{f[3]} ❓{f[4]}")

    print(f"\nDone at {datetime.now().isoformat()}")

if __name__ == "__main__":
    main()
