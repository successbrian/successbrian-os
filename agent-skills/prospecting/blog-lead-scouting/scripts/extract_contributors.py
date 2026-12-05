#!/usr/bin/env python3
"""
Extract contributors from GitHub repositories for blog lead scouting.
Usage: python3 extract_contributors.py
Output: contributors.json (list of contributor dicts)
"""

import subprocess
import re
import json
from pathlib import Path

def extract_contributors(repo_path):
    """Extract contributors from a git repo"""
    try:
        # Get git log with format: Author Name|Author Email
        result = subprocess.run(
            ['git', 'log', '--format=%an|%ae', '--no-merges'],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode != 0:
            print(f"Error in {repo_path}: {result.stderr}")
            return []
            
        contributors = []
        for line in result.stdout.strip().split('\n'):
            if not line or '|' not in line:
                continue
                
            name, email = line.split('|', 1)
            
            # Filter out bots and noreply emails
            if '@users.noreply.github.com' in email:
                continue
            if any(bot in name.lower() for bot in ['dependabot[bot]', 'squiggler-app[bot]', 'jekyllbot']):
                continue
            if 'bot' in name.lower() and ('[' in name or ']' in name):
                continue
                
            contributors.append({
                'name': name.strip(),
                'email': email.strip()
            })
        
        return contributors
    except Exception as e:
        print(f"Exception processing {repo_path}: {e}")
        return []

def parse_name(full_name):
    """Parse full name into first and last name"""
    # Handle common patterns
    parts = full_name.strip().split()
    if not parts:
        return '', ''
    if len(parts) == 1:
        return parts[0], ''  # Only first name
    # Assume first part is first name, rest is last name
    # This handles "First Last", "First Middle Last", etc.
    first_name = parts[0]
    last_name = ' '.join(parts[1:])
    return first_name, last_name

def main():
    repos = [
        ('strapi', 'strapi'),
        ('directus', 'Directus'),
        ('payload', 'payload'),
        ('sanity', 'sanity'),
        ('wintercms', 'wintercms'),
        ('jekyll', 'jekyll'),
        ('docusaurus', 'docusaurus'),
        ('hugo', 'hugo'),
        ('freshrss', 'FreshRSS'),
        ('plausible', 'analytics'),
        ('giscus', 'giscus')
    ]
    
    base_path = Path('/tmp/blog_scout_prospects')
    all_contributors = []
    
    for repo_name, repo_dir in repos:
        repo_path = base_path / repo_dir
        if not repo_path.exists():
            print(f"Repo {repo_dir} not found, skipping")
            continue
            
        print(f"Extracting from {repo_name}...")
        contributors = extract_contributors(repo_path)
        print(f"  Found {len(contributors)} contributors")
        
        for contrib in contributors:
            first_name, last_name = parse_name(contrib['name'])
            if first_name:  # Only keep if we have a first name
                all_contributors.append({
                    'first_name': first_name,
                    'last_name': last_name,
                    'email': contrib['email'],
                    'source': repo_name
                })
    
    # Deduplicate by email (case-insensitive)
    seen_emails = set()
    unique_contributors = []
    for contrib in all_contributors:
        email_lower = contrib['email'].lower()
        if email_lower not in seen_emails:
            seen_emails.add(email_lower)
            unique_contributors.append(contrib)
    
    print(f"\nTotal unique contributors: {len(unique_contributors)}")
    
    # Show first 20 as examples
    print("\nFirst 20 contributors:")
    for i, contrib in enumerate(unique_contributors[:20]):
        print(f"{i+1}. {contrib['first_name']} {contrib['last_name']} <{contrib['email']}> [{contrib['source']}]")
    
    # Save to JSON for inspection
    with open(base_path / 'contributors.json', 'w') as f:
        json.dump(unique_contributors, f, indent=2)
    
    return unique_contributors

if __name__ == '__main__':
    main()