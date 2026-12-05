#!/usr/bin/env python3
import sys
import sqlite3
import re
import urllib.request
import json
from datetime import datetime, timezone
import urllib.parse

DB_PATH = "/home/successbrian/.hermes/profiles/altair/ecosystem_central.db"
LOG_FILE = "/home/successbrian/.hermes/profiles/altair/logs/discover_companies.log"
HN_ALGOLIA_URL = "https://hn.algolia.com/api/v1/search"

def log(msg):
    line = f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")

def fetch_hn_algolia(query, tags="comment,story", per_page=50):
    try:
        url = f"{HN_ALGOLIA_URL}?query={urllib.parse.quote(query)}&tags={tags}&hitsPerPage={per_page}"
        req = urllib.request.Request(url, headers={
            "User-Agent": "AltairDiscovery/1.0"
        })
        resp = urllib.request.urlopen(req, timeout=30)
        data = json.loads(resp.read())
        return data
    except Exception as e:
        log(f"Failed to query HN Algolia: {e}")
        return None

def extract_company_info(comment_text):
    if not comment_text:
        return None
    text = comment_text.lower()
    first_line = comment_text.split('\n')[0] if '\n' in comment_text else comment_text
    first_line = first_line.replace('<br>', ' ').replace('<p>', ' ').replace('</p>', ' ')
    
    # HN "Who is hiring" format: "CompanyName | Role | Location | TYPE | Full Time | VISA"
    # or "CompanyName - Role - Location"
    parts = first_line.split('|')
    if parts and len(parts) > 1:
        name = parts[0].strip()
        if re.match(r'^[A-Z][A-Za-z0-9\.\-]*(?:\s+[A-Z][A-Za-z0-9\.\-]*)*$', name) and 2 <= len(name) <= 60:
            word_count = len(name.split())
            if 1 <= word_count <= 4:
                pass
            else:
                name = None
        else:
            name = None
    else:
        dash_parts = first_line.split(' - ')
        if len(dash_parts) > 1:
            name = dash_parts[0].strip()
            if re.match(r'^[A-Z][A-Za-z0-9\.\-]*(?:\s+[A-Z][A-Za-z0-9\.\-]*)*$', name) and 2 <= len(name) <= 60:
                word_count = len(name.split())
                if 1 <= word_count <= 4:
                    pass
                else:
                    name = None
            else:
                name = None
        else:
            name = None
    
    if not name:
        return None
    
    name_lower = name.lower()
    bad_patterns = [
        'we are', 'we\'re', 'looking for', 'hiring', 'positions', 'roles',
        'engineer', 'developer', 'full-time', 'part-time', 'remote', 'onsite',
        'visa', 'h1b', 'h-1b', 'please', 'contact', 'email', 'apply',
        'senior', 'junior', 'lead', 'principal', 'staff', 'architect',
        'frontend', 'backend', 'fullstack', 'full stack', 'platform',
        'infra', 'infrastructure', 'product', 'tech', 'technology',
        'machine learning', 'deep learning', 'data science', 'nlp',
        'computer vision', 'artificial intelligence', 'ai', 'ml',
        'hi ', 'hello', 'thanks', 'thank you', 'zocdoc is', 'machine learning',
        'thinknum', 'incorrect', 'senior engineers', 'frontend', 'full stack'
    ]
    if any(bad in name_lower for bad in bad_patterns):
        return None
    if not re.match(r'^[A-Z].*[A-Za-z]', name):
        return None
    if len(name.split()) > 4:
        return None
    
    details = {
        'city_state': None,
        'job_type': None,
        'visa': None,
        'tech_stack': None
    }
    cs_match = re.search(r'([A-Za-z\s]+),\s*([A-Z]{2})', comment_text)
    if cs_match:
        details['city_state'] = f"{cs_match.group(1).strip()}, {cs_match.group(2)}"
    if re.search(r'h1.b|h1b|visa', text, re.I):
        details['visa'] = True
    if re.search(r'full.time|full.time|part.time', text, re.I):
        details['job_type'] = 'Full/Part Time'
    tech_keywords = ['python', 'javascript', 'typescript', 'rust', 'go', 'java', 'c++', 'c#', 'ruby', 'php', 'machine learning', 'deep learning', 'llm', 'ai', 'data science', 'nlp', 'computer vision', 'cloud', 'aws', 'gcp', 'docker', 'kubernetes', 'k8s']
    found_tech = [t for t in tech_keywords if t.lower() in text]
    if found_tech:
        details['tech_stack'] = ', '.join(found_tech[:5])
    return {
        'company': name,
        'details': details,
        'raw_text': first_line
    }

def upsert_company(conn, name, website, source_board, admin_ratio, ai_ratio, ai_need, growth_flat, recent_change, news_volume, tech_gap, sentiment_pain, signal_notes):
    cur = conn.cursor()
    now = datetime.now(timezone.utc).isoformat()
    cur.execute("SELECT id, job_count FROM companies WHERE name = ? AND (website = ? OR (website IS NULL AND ? IS NULL))", (name, website, website))
    row = cur.fetchone()
    if row:
        cid, old_count = row
        new_count = old_count + 1
        cur.execute("""UPDATE companies SET
            website = COALESCE(?, website),
            source_board = ?,
            job_count = ?,
            admin_job_ratio = ?,
            ai_tech_stack_mentioned = ?,
            ai_roles_detected = ?,
            last_job_ad_scan = ?,
            last_seen = ?,
            signal_notes = ?,
            discovered_via = 'ai_agency'
            WHERE id = ?""",
            (website, source_board, new_count,
             admin_ratio,
             '',
             '',
             now, now,
             signal_notes,
             cid))
    else:
        cur.execute("""INSERT INTO companies
            (name, website, source_board, first_seen, last_seen, job_count,
             admin_job_ratio, ai_tech_stack_mentioned, ai_roles_detected,
             last_job_ad_scan, signal_notes, discovered_via)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ai_agency')""",
            (name, website, source_board, now, now, 1,
             admin_ratio,
             '', '', now, signal_notes))
    conn.commit()

def main():
    log("Starting company discovery via HN Algolia (Who is hiring)")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    
    story_data = fetch_hn_algolia("Ask HN: Who is hiring?", tags="story", per_page=10)
    if not story_data or 'hits' not in story_data or len(story_data['hits']) == 0:
        log("No 'Who is hiring' story found")
        conn.close()
        return
    story = story_data['hits'][0]
    story_id = story.get('objectID')
    story_title = story.get('story_title', '')
    log(f"Found story ID: {story_id} - {story_title}")
    
    comment_data = fetch_hn_algolia("", tags=f"comment,story_{story_id}", per_page=200)
    if not comment_data or 'hits' not in comment_data:
        log("No comments data for story")
        conn.close()
        return
    comment_hits = comment_data['hits']
    log(f"Got {len(comment_hits)} comment hits")
    
    by_company = {}
    for hit in comment_hits:
        comment_text = hit.get('comment_text', '')
        extracted = extract_company_info(comment_text)
        if not extracted or not extracted['company']:
            continue
        company_name = extracted['company'].strip()
        if company_name.lower() in ['ask', 'hn', 'hiring', 'who', 'is', 'about', 'please', 'state', 'only', 'please', 'no', 'include', 'don', 't', 'please']:
            continue
        if len(company_name) < 3:
            continue
        key = company_name.lower()
        by_company.setdefault(key, []).append(extracted)
    
    log(f"Found {len(by_company)} unique companies")
    
    total = 0
    for company_name, comments in by_company.items():
        all_text = ' '.join([c.get('raw_text','') for c in comments])
        all_details = {}
        for c in comments:
            d = c.get('details', {})
            for k, v in d.items():
                if v and k not in all_details:
                    all_details[k] = v
            if d.get('tech_stack'):
                if not all_details.get('tech_stack'):
                    all_details['tech_stack'] = d['tech_stack']
                elif d['tech_stack'] not in all_details.get('tech_stack', ''):
                    all_details['tech_stack'] = all_details.get('tech_stack', '') + ', ' + d['tech_stack']
        
        ai_keywords = ['ai', 'machine learning', 'deep learning', 'llm', 'langchain', 'prompt engineer', 'mlops', 'data scientist', 'research scientist', 'nlp', 'computer vision', 'pytorch', 'tensorflow', 'huggingface', 'openai', 'anthropic', 'rag', 'vector database', 'embeddings']
        admin_keywords = ['assistant', 'coordinator', 'specialist', 'representative', 'clerk', 'admin', 'operations', 'support', 'help desk', 'customer service', 'sales', 'account manager', 'recruiter', 'hr', 'human resources', 'office manager', 'executive assistant', 'administrative', 'data entry', 'receptionist', 'billing', 'collections', 'claims', 'processor', 'scheduler', 'dispatcher']
        ai_count = sum(1 for k in ai_keywords if k in all_text.lower())
        admin_count = sum(1 for k in admin_keywords if k in all_text.lower())
        total_keywords = len(ai_keywords) + len(admin_keywords)
        ai_ratio = ai_count / total_keywords if total_keywords > 0 else 0
        admin_ratio = admin_count / total_keywords if total_keywords > 0 else 0
        ai_need = min(10.0, (admin_ratio * 6.0) + (ai_ratio * 4.0))
        
        signal_notes = f"admin_ratio={admin_ratio:.2f}; ai_keyword_ratio={ai_ratio:.2f}; company={company_name}; comment_count={len(comments)}"
        website = None
        
        upsert_company(conn, company_name, website, 'hn_whos_hiring',
                       admin_ratio, ai_ratio, ai_need,
                       0, 0, 0.0, 0, 0, signal_notes)
        total += 1
    
    conn.commit()
    conn.close()
    log(f"Discovery complete. Processed {total} company entries from HN comments.")

if __name__ == '__main__':
    main()