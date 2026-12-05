#!/usr/bin/env python3
"""
Business Credit Prospecting Script - Aug 2026 Edition
Based on session learnings from business-credit-scout skill
"""

import requests
import json
import time
import re
import html
import sys

# Configuration
GITHUB_HEADERS = {
    "Accept": "application/vnd.github.v3+json",
    "User-Agent": "BusinessCreditScout/2.0"
}
HN_HEADERS = {"User-Agent": "BusinessCreditScout/2.0"}
DELAY_BETWEEN_REQUESTS = 2.5  # Seconds to avoid rate limiting

def log(msg):
    print(f"[*] {msg}")

def github_search_commits(query, per_page=10):
    """Search GitHub commits for business credit terms"""
    url = f"https://api.github.com/search/commits?q={requests.utils.quote(query)}&per_page={per_page}&sort=committer-date&order=desc"
    try:
        resp = requests.get(url, headers=GITHUB_HEADERS, timeout=15)
        if resp.status_code == 200:
            return resp.json().get("items", [])
        elif resp.status_code == 403:
            log("GitHub API rate limit hit - waiting longer")
            time.sleep(10)
            return []
        else:
            log(f"GitHub API error {resp.status_code} for query: {query}")
            return []
    except Exception as e:
        log(f"Error searching GitHub commits: {e}")
        return []

def get_github_user(login):
    """Get GitHub user profile"""
    url = f"https://api.github.com/users/{login}"
    try:
        resp = requests.get(url, headers=GITHUB_HEADERS, timeout=10)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception as e:
        log(f"Error fetching GitHub user {login}: {e}")
        return None

def get_hn_user(username):
    """Get Hacker News user profile"""
    url = f"https://hacker-news.firebaseio.com/v0/user/{username}.json"
    try:
        resp = requests.get(url, headers=HN_HEADERS, timeout=10)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception as e:
        log(f"Error fetching HN user {username}: {e}")
        return None

def deobfuscate_email(text):
    """Extract and deobfuscate email from text"""
    if not text:
        return []
    
    # Common obfuscation patterns
    patterns = [
        (r'\[\s*at\s*\]', '@'),
        (r'\[\s*dot\s*\]', '.'),
        (r'\s+at\s+', '@'),
        (r'\s+dot\s+', '.'),
        (r'\(at\)', '@'),
        (r'\(dot\)', '.'),
        (r'\[\s*@\s*\]', '@'),
        (r'\[\s*\.\s*\]', '.'),
    ]
    
    deobfuscated = text
    for pattern, replacement in patterns:
        deobfuscated = re.sub(pattern, replacement, deobfuscated, flags=re.IGNORECASE)
    
    # Extract emails
    email_pattern = r'[\w\.-]+@[\w\.-]+\.[\w]{2,}'
    emails = re.findall(email_pattern, deobfuscated)
    
    # Filter out obvious non-personal emails
    filtered = []
    for email in emails:
        email_lower = email.lower()
        if not any(bad in email_lower for bad in ['noreply', 'github', 'example', 'test', 'localhost']):
            filtered.append(email)
    
    return list(set(filtered))  # Remove duplicates

def search_hn_ask_posts(topics):
    """Search for Ask HN posts on business topics"""
    post_ids = []
    for topic in topics:
        url = f"https://hn.algolia.com/api/v1/search?query={requests.utils.quote(f'Ask HN {topic}')}&hitsPerPage=10"
        try:
            resp = requests.get(url, headers=HN_HEADERS, timeout=15)
            if resp.status_code == 200:
                hits = resp.json().get("hits", [])
                for hit in hits:
                    if hit.get("title", "").startswith("Ask HN"):
                        post_ids.append(hit.get("objectID"))
            time.sleep(0.5)
        except Exception as e:
            log(f"Error searching HN for {topic}: {e}")
    return list(set(post_ids))

def get_hn_post_comments(post_id):
    """Get comments from an HN post"""
    url = f"https://hacker-news.firebaseio.com/v0/item/{post_id}.json"
    try:
        resp = requests.get(url, headers=HN_HEADERS, timeout=10)
        if resp.status_code == 200:
            item = resp.json()
            return item.get("kids", [])
        return []
    except Exception as e:
        log(f"Error fetching HN post {post_id}: {e}")
        return []

def get_hn_comment(comment_id):
    """Get a specific HN comment"""
    url = f"https://hacker-news.firebaseio.com/v0/item/{comment_id}.json"
    try:
        resp = requests.get(url, headers=HN_HEADERS, timeout=10)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception as e:
        log(f"Error fetching HN comment {comment_id}: {e}")
        return None

def main():
    log("Starting business credit prospecting session...")
    
    # Define search terms based on session learnings
    github_terms = [
        "building business credit",
        "business credit score", 
        "company credit",
        "corporate credit card",
        "duns number business",
        "EIN business credit",
        "vendor tradeline setup",
        "credit builder service",
        "funding round",
        "just raised funding"
    ]
    
    hn_topics = [
        "business credit",
        "startup funding", 
        "small business loan",
        "entrepreneur",
        "side project",
        "9-5 coding job",
        "solo entrepreneur"
    ]
    
    prospects = []
    
    # GitHub search
    log("Searching GitHub commits...")
    for term in github_terms:
        log(f"  Searching for: '{term}'")
        commits = github_search_commits(term, per_page=10)
        
        for commit in commits:
            try:
                commit_author = commit.get("commit", {}).get("author", {})
                email = commit_author.get("email", "")
                name = commit_author.get("name", "")
                author_obj = commit.get("author") or {}
                login = author_obj.get("login", "")
                
                # Skip if no email or noreply/GitHub-generated
                if not email or "noreply" in email or "@users.noreply.github.com" in email:
                    continue
                
                # Get GitHub profile for more info
                user_data = None
                if login:
                    user_data = get_github_user(login)
                    time.sleep(DELAY_BETWEEN_REQUESTS)
                
                prospect = {
                    "source": "github",
                    "login": login,
                    "name": name or (user_data.get("name") if user_data else ""),
                    "email": email,
                    "company": user_data.get("company", "") if user_data else "",
                    "location": user_data.get("location", "") if user_data else "",
                    "bio": user_data.get("bio", "")[:200] if user_data else "",
                    "repo": commit.get("repository", {}).get("full_name", ""),
                    "commit_message": commit_author.get("message", "")[:200],
                    "search_term": term
                }
                prospects.append(prospect)
                log(f"    Found: {prospect['name']} <{prospect['email']}>")
                
            except Exception as e:
                log(f"    Error processing commit: {e}")
        
        time.sleep(DELAY_BETWEEN_REQUESTS)  # Delay between different search terms
    
    # HN search
    log("Searching Hacker News Ask posts...")
    hn_post_ids = search_hn_ask_posts(hn_topics)
    log(f"  Found {len(hn_post_ids)} relevant Ask HN posts")
    
    for post_id in hn_post_ids[:5]:  # Limit to avoid too many requests
        log(f"  Checking HN post {post_id}")
        comment_ids = get_hn_post_comments(post_id)
        
        for comment_id in comment_ids[:10]:  # Check first 10 comments
            comment = get_hn_comment(comment_id)
            if comment:
                author = comment.get("author", "")
                if author:
                    user_data = get_hn_user(author)
                    if user_data:
                        about = user_data.get("about", "") or ""
                        emails = deobfuscate_email(about)
                        karma = user_data.get("karma", 0)
                        
                        # Look for business indicators
                        is_business = any(kw in about.lower() for kw in 
                                        ["founder", "ceo", "owner", "entrepreneur", 
                                         "startup", "business", "company", "co-founder"])
                        
                        if emails and is_business:
                            prospect = {
                                "source": "hn",
                                "hn_username": author,
                                "name": "",  # Would need to parse from about
                                "email": emails[0],
                                "karma": karma,
                                "about": about[:200],
                                "post_id": post_id
                            }
                            prospects.append(prospect)
                            log(f"    HN Prospect: {author} <{emails[0]}> (karma: {karma})")
            
            time.sleep(0.3)  # Delay between comment requests
        
        time.sleep(1)  # Delay between posts
    
    # Output results
    log(f"\n=== PROSPECTING COMPLETE ===")
    log(f"Found {len(prospects)} total prospects")
    
    # Save to file for inspection
    with open("/tmp/business_credit_prospects.json", "w") as f:
        json.dump(prospects, f, indent=2)
    log("Prospects saved to /tmp/business_credit_prospects.json")
    
    # Print summary
    for p in prospects:
        if p["source"] == "github":
            print(f"GITHUB: {p.get('name','Unknown')} ({p.get('login','no-login')}) <{p.get('email','no-email')}>")
            if p.get('company'):
                print(f"        {p['company']} | {p.get('location','')}")
        else:
            print(f"HN: {p.get('hn_username','unknown')} <{p.get('email','no-email')}> (karma: {p.get('karma',0)})")
            if p.get('about'):
                print(f"        {p['about']}")

if __name__ == "__main__":
    main()