#!/usr/bin/env python3
import sys
import sqlite3
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import hashlib
import json
import urllib.parse

DB_PATH = "/home/successbrian/.hermes/profiles/altair/ecosystem_central.db"
LOG_FILE = "/home/successbrian/.hermes/profiles/altair/logs/discover_companies.log"
HN_ALGOLIA_KEY = "ZKZXGXY-5GDM452-Q00E6KR-H61A1ZK"
HN_ALGOLIA_URL = "http://localhost:3000/api/v1/search"

def log(msg):
    line = f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
    print(line)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")

def fetch_hn_algolia(query, tags="comment,story", per_page=50):
    """Query HN Algolia search API"""
    try:
        url = f"{HN_ALGOLIA_URL}?query={urllib.parse.quote(query)}&tags={tags}&hitsPerPage={per_page}"
        req = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {HN_ALGOLIA_KEY}",
            "User-Agent": "AltairDiscovery/1.0"
        })
        resp = urllib.request.urlopen(req, timeout=30)
        data = json.loads(resp.read())
        return data
    except Exception as e:
        log(f"Failed to query HN Algolia: {e}")
        return None

def extract_company_info(comment_text):
    """Extract company name and details from a HN comment."""
    if not comment_text:
        return None
    text = comment_text.lower()
    first_line = comment_text.split('\n')[0] if '\n' in comment_text else comment_text
    first_line = first_line.replace('<br>', ' ').replace('<p>', ' ').replace('</p>', ' ')
    
    parts = first_line.split('|')
    if parts:
        name = parts[0].strip()
    else:
        name = first_line.strip()
    
    name = re.sub(r'\s+\|.*$', '', name).strip()
    name = re.sub(r'^\s*[-–—]\s*', '', name).strip()
    
    if len(name) < 2:
        return None
    
    name = re.sub(r'\b(hiring|job|positions|roles|engineer|developer|ml|ai|software|developer|full.time|part.time|onsite|remote|visa|h1-b)\b', '', name, flags=re.I)
    name = name.strip()
    
    if len(name) < 2:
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

def compute_signals(jobs):
    total = len(jobs)
    if total == 0:
        return 0.0, 0.0, 0, 0, 0, 0, 0, 0, 0
    ai_keywords = ['ai', 'machine learning', 'deep learning', 'llm', 'langchain', 'prompt engineer', 'mlops', 'data scientist', 'research scientist', 'nlp', 'computer vision', 'pytorch', 'tensorflow', 'huggingface', 'openai', 'anthropic', 'rag', 'vector database', 'embeddings']
    admin_keywords = ['assistant', 'coordinator', 'specialist', 'representative', 'clerk', 'admin', 'operations', 'support', 'help desk', 'customer service', 'sales', 'account manager', 'recruiter', 'hr', 'human resources', 'office manager', 'executive assistant', 'administrative', 'data entry', 'receptionist', 'billing', 'collections', 'claims', 'processor', 'scheduler', 'dispatcher']
    ai_jobs = 0
    admin_jobs = 0
    for j in jobs:
        text = (j.get('title','') + ' ' + j.get('description','')).lower()
        if any(k in text for k in ai_keywords):
            ai_jobs += 1
        if any(k in text for k in admin_keywords):
            admin_jobs += 1
    admin_ratio = admin_jobs / total if total > 0 else 0.0
    ai_ratio = ai_jobs / total if total > 0 else 0.0
    ai_need = min(10.0, (admin_ratio * 6.0) + (ai_ratio * 4.0))
    growth_flat = 0
    recent_change = 0
    news_volume = 0.0
    tech_gap = 0
    sentiment_pain = 0
    return admin_ratio, ai_ratio, ai_need, growth_flat, recent_change, news_volume, tech_gap, sentiment_pain, ai_jobs, admin_jobs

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
             '', '',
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
    log("Starting company discovery via HN Algolia")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    
    data = fetch_hn_algolia("AI hiring", tags="comment,story", per_page=100)
    if not data or 'hits' not in data:
        log("No HN Algolia data returned")
        conn.close()
        return
    
    log(f"Got {len(data['hits'])} hits from HN Algolia")
    
    story_hits = [h for h in data['hits'] if 'who is hiring' in h.get('story_title', '').lower()]
    if story_hits:
        story_id = story_hits[0].get('story_id')
        log(f"Found story ID: {story_id}")
        data2 = fetch_hn_algolia("", tags=f"comment,story_{story_id}", per_page=200)
        if not data2 or 'hits' not in data2:
            log("No second query data")
            conn.close()
            return
        comment_hits = data2['hits']
    else:
        comment_hits = [h for h in data['hits'] if h.get('_tags', []) and 'comment' in h['_tags']]
    
    log(f"Processing {len(comment_hits)} comment hits")
    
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
        
        upsert_company(conn, company_name, website, 'hn_algolia',
                       admin_ratio, ai_ratio, ai_need,
                       0, 0, 0.0, 0, 0, signal_notes)
        total += 1
    
    conn.commit()
    conn.close()
    log(f"Discovery complete. Processed {total} company entries from HN comments.")

if __name__ == '__main__':
    main()