#!/usr/bin/env python3
"""
Blog idea deduplication helper for continuous-blog-idea-discovery.
Canonicalizes candidates by topic + intent + keyword + angle and rejects exact/near-duplicates.
Usage: python3 dedup_candidates.py --input candidates.jsonl --output deduped.jsonl
"""

import argparse
import json
import re
import sys
from difflib import SequenceMatcher

def normalize(text):
    text = text.lower().strip()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text

def similarity(a, b):
    return SequenceMatcher(None, normalize(a), normalize(b)).ratio()

def canonical_keyword(keyword):
    """Normalize keyword for dedup comparison."""
    kw = normalize(keyword)
    # Remove common filler words
    fillers = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'of', 'in', 'on', 'at', 'to', 'for', 'with', 'and', 'or', 'how', 'what', 'why', 'when', 'where'}
    tokens = [t for t in kw.split() if t not in fillers]
    return ' '.join(sorted(tokens))

def deduplicate(candidates, threshold=0.85):
    """Deduplicate candidates by keyword + topic + angle similarity.
    
    Returns: (deduped_list, rejected_list)
    """
    deduped = []
    rejected = []
    
    for cand in candidates:
        is_duplicate = False
        canonical_kw = canonical_keyword(cand.get('target_keyword', ''))
        
        for existing in deduped:
            existing_kw = canonical_keyword(existing.get('target_keyword', ''))
            
            # Check keyword similarity
            kw_sim = similarity(canonical_kw, existing_kw)
            
            # Check title similarity
            title_sim = similarity(cand.get('title', ''), existing.get('title', ''))
            
            if kw_sim >= threshold or title_sim >= threshold:
                rejected.append({
                    'candidate': cand,
                    'matched_existing': existing['id'],
                    'reason': 'near-duplicate',
                    'kw_similarity': kw_sim,
                    'title_similarity': title_sim
                })
                is_duplicate = True
                break
        
        if not is_duplicate:
            cand['id'] = f"cand_{len(deduped) + 1}"
            deduped.append(cand)
    
    return deduped, rejected

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Deduplicate blog idea candidates')
    parser.add_argument('--input', required=True, help='Input candidates JSONL file')
    parser.add_argument('--output', required=True, help='Output deduped candidates JSONL file')
    parser.add_argument('--rejected', default='rejected.jsonl', help='Rejected candidates file')
    parser.add_argument('--threshold', type=float, default=0.85, help='Similarity threshold')
    args = parser.parse_args()
    
    candidates = []
    with open(args.input) as f:
        for line in f:
            line = line.strip()
            if line:
                candidates.append(json.loads(line))
    
    deduped, rejected = deduplicate(candidates, threshold=args.threshold)
    
    with open(args.output) as f:
        for cand in deduped:
            f.write(json.dumps(cand) + '\n')
    
    with open(args.rejected) as f:
        for rej in rejected:
            f.write(json.dumps(rej) + '\n')
    
    print(f"Processed {len(candidates)} candidates")
    print(f"Kept {len(deduped)} unique candidates")
    print(f"Rejected {len(rejected)} duplicates")
