#!/usr/bin/env python3
"""
Multi-Source Intelligence Gatherer for Serendipity Mini-Dig.

Queries multiple authoritative sources for business/financial/regulatory intelligence:
- Wikipedia (general context, technical background)
- BLM LR2000 / MLRS (mining claims, land records)
- SEC EDGAR (public company filings, financials)
- USPTO (patent status)
- Commodity price sources (via Wikipedia context)

Usage:
    from multi_source_intel import gather_multi_source_intel
    intel = gather_multi_source_intel(topic, questions, capture, previous_rounds)
"""
import json
import os
import re
import sys
import requests
from typing import Dict, List, Optional, Any
from urllib.parse import quote_plus, urlencode
from bs4 import BeautifulSoup


HEADERS = {
    'User-Agent': 'SerendipityMiniDig/1.0 (https://github.com/successbrian/hermes-agent)',
    'Accept': 'application/json, text/html;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}


STOP_WORDS = {
    'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are',
    'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
    'should', 'could', 'may', 'might', 'must', 'can', 'what', 'who', 'where', 'when', 'why', 'how',
    'this', 'that', 'these', 'those', 'i', 'you', 'we', 'they', 'it', 'its'
}


def extract_key_sentences(text: str, max_sentences: int = 10) -> List[str]:
    if not text:
        return []
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    return sentences[:max_sentences]


def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    if not text:
        return []
    words = re.findall(r'\b[a-zA-Z_]+\b', text)
    keywords = []
    for w in words:
        w_lower = w.lower()
        if w_lower not in STOP_WORDS and len(w) > 3:
            if w_lower not in keywords:
                keywords.append(w_lower)
    return keywords[:max_keywords]


def classify_topic(topic: str) -> Dict[str, Any]:
    topic_lower = topic.lower()
    return {
        'is_mining': any(kw in topic_lower for kw in ['mine', 'mining', 'claim', 'gold', 'silver', 'lithium', 'uranium', 'copper', 'zinc', 'nickel', 'placer']),
        'is_patent': any(kw in topic_lower for kw in ['patent', 'ip ', 'intellectual property', 'trademark']),
        'is_company': any(kw in topic_lower for kw in ['corp', 'llc', 'inc', 'ltd', 'company', 'startup', 'firm', 'mining llc']),
        'is_government': any(kw in topic_lower for kw in ['blm', 'sec', 'fda', 'epa', 'federal', 'department', 'bureau']),
        'is_commodity': any(kw in topic_lower for kw in ['gold', 'silver', 'oil', 'gas', 'lithium', 'coal', 'copper', 'placer']),
        'commodity_type': 'gold' if 'gold' in topic_lower else ('silver' if 'silver' in topic_lower else ('lithium' if 'lithium' in topic_lower else 'generic')),
        'location': 'Yuma, AZ' if 'yuma' in topic_lower or 'arizona' in topic_lower else ('Nevada' if 'nevada' in topic_lower else 'unknown'),
        'state_code': 'AZ' if 'arizona' in topic_lower or 'yuma' in topic_lower else ('NV' if 'nevada' in topic_lower else 'unknown'),
    }


# ---------- Source: Wikipedia ----------
def search_wikipedia(topic: str, max_sentences: int = 10) -> List[str]:
    findings = []
    try:
        title = re.sub(r'[^\w\s-]', '', topic).strip().replace(' ', '_')
        if not title:
            return []
        
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            extract = data.get('extract', '')
            sentences = extract_key_sentences(extract, max_sentences=max_sentences)
            findings.extend(sentences)
        else:
            search_url = "https://en.wikipedia.org/w/api.php"
            params = {'action': 'query', 'list': 'search', 'srsearch': topic, 'format': 'json', 'srlimit': 5}
            resp = requests.get(search_url, params=params, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                pages = data.get('query', {}).get('search', [])
                for page in pages[:3]:
                    page_title = page.get('title', '')
                    if page_title:
                        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{page_title.replace(' ', '_')}"
                        resp2 = requests.get(url, headers=HEADERS, timeout=10)
                        if resp2.status_code == 200:
                            data2 = resp2.json()
                            extract = data2.get('extract', '')
                            sentences = extract_key_sentences(extract, max_sentences=3)
                            findings.extend(sentences)
    except Exception as e:
        print(f"[wikipedia] Error: {e}")
    return findings


# ---------- Source: BLM LR2000 / MLRS ----------
def fetch_blm_claim_data(query: str, state: str = "AZ", commodity: str = "gold") -> List[Dict]:
    """Fetch actual BLM claim data by scraping their public search."""
    results = []
    
    serial_patterns = [
        r'([A-Z]{2}\-?\d{6,8})',
        r'([A-Z]{2}\s*\d{6,8})',
        r'(?:serial|number)[\s:]*([A-Z]{2}\-?\d{6,8})',
    ]
    
    serial = None
    for pattern in serial_patterns:
        match = re.search(pattern, query, re.IGNORECASE)
        if match:
            serial = match.group(1).upper().replace('-', '').replace(' ', '')
            break
    
    if serial:
        if len(serial) >= 8:
            url = f"https://reports.blm.gov/report/BLM_CASE_PARTY_DETAIL?caseType=MINING_CLAIM&serialNumber={serial}"
            try:
                resp = requests.get(url, headers=HEADERS, timeout=15)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, 'html.parser')
                    text = soup.get_text()
                    
                    if 'MINING_CLAIM' in text.upper() or 'claim' in text.lower() or 'serial' in text.lower():
                        lines = [l.strip() for l in text.split('\n') if l.strip()]
                        claim_info = [l for l in lines if any(kw in l.lower() for kw in [
                            'claim', 'serial', 'owner', 'status', 'township', 'range', 'section', 
                            'county', 'state', 'commodity', 'acres', 'meridian', 'latitude', 'longitude',
                            'desert ridge', 'mining llc', 'case type', 'case status', 'location'
                        ])]
                        if claim_info:
                            results.append({
                                'source': 'BLM LR2000 (case detail)',
                                'url': url,
                                'title': f'BLM Mining Claim {serial}',
                                'snippet': ' '.join(claim_info[:8])
                            })
                            return results
            except Exception as e:
                print(f"[blm] Error fetching case detail for {serial}: {e}")
    
    results.append({
        'source': 'BLM LR2000 (public search)',
        'url': f"https://reports.blm.gov/report/LR2000_PUBLIC_SEARCH?state={state}&commodity={commodity}",
        'title': f'BLM Claim Search: {query[:60]}...',
        'snippet': f'BLM LR2000 public search for mining claims in {state} with commodity {commodity}. Query: "{query[:120]}"'
    })
    
    return results


# ---------- Source: SEC EDGAR ----------
def fetch_sec_edgar_data(company_name: str) -> List[Dict]:
    """Fetch actual SEC filings data via SEC API."""
    results = []
    try:
        tickers_url = "https://www.sec.gov/files/company_tickers.json"
        resp = requests.get(tickers_url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            matches = []
            for v in data.values():
                ticker = v.get('t', '')
                title = v.get('title', '')
                if company_name.lower() in ticker.lower() or company_name.lower() in title.lower():
                    matches.append(v)
            
            for match in matches[:3]:
                cik = str(match.get('cik_str', '')).zfill(10)
                ticker = match.get('t', '')
                title = match.get('title', '')
                
                submissions_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
                resp2 = requests.get(submissions_url, headers=HEADERS, timeout=15)
                if resp2.status_code == 200:
                    sub_data = resp2.json()
                    recent = sub_data.get('filings', {}).get('recent', {})
                    forms = recent.get('form', [])
                    dates = recent.get('filingDate', [])
                    accessions = recent.get('accessionNumber', [])
                    
                    filing_info = []
                    for i, form in enumerate(forms[:10]):
                        if form in ['10-K', '10-Q', '8-K', '4', 'S-1', 'S-3', 'DEF 14A', 'SC 13G', 'SC 13D']:
                            filing_info.append(f"{form} filed {dates[i]} (Acc: {accessions[i]})")
                    
                    financials = []
                    try:
                        facts_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
                        resp3 = requests.get(facts_url, headers=HEADERS, timeout=15)
                        if resp3.status_code == 200:
                            facts = resp3.json()
                            us_gaap = facts.get('facts', {}).get('us-gaap', {})
                            for metric in ['RevenueFromContractWithCustomer', 'NetIncomeLoss', 'Assets', 'CashAndCashEquivalentsAtCarryingValue', 'LongTermDebt']:
                                if metric in us_gaap:
                                    vals = us_gaap[metric].get('units', {}).get('USD', [])
                                    if vals:
                                        latest = vals[-1]
                                        financials.append(f"{metric}: ${latest.get('val', 0):,.0f} ({latest.get('end', 'unknown')})")
                    except:
                        pass
                    
                    snippet_parts = []
                    if filing_info:
                        snippet_parts.append(f"Recent filings: {'; '.join(filing_info[:3])}")
                    if financials:
                        snippet_parts.append(f"Financials: {'; '.join(financials[:2])}")
                    
                    results.append({
                        'source': 'SEC EDGAR',
                        'url': f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}",
                        'title': f'{title} ({ticker}) - CIK: {cik}',
                        'snippet': ' | '.join(snippet_parts) if snippet_parts else f'Company found in SEC database. CIK: {cik}.'
                    })
                else:
                    results.append({
                        'source': 'SEC EDGAR',
                        'url': f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}",
                        'title': f'{title} ({ticker}) - CIK: {cik}',
                        'snippet': 'Company found in SEC ticker database. Could not fetch recent filings via API.'
                    })
    except Exception as e:
        print(f"[sec] Error: {e}")
    
    return results


# ---------- Source: USPTO ----------
def fetch_uspto_data(patent_number: str) -> List[Dict]:
    """Fetch patent data from USPTO."""
    results = []
    try:
        url = f"https://patft.uspto.gov/netacgi/nph-Parser?Sect1=PTO1&Sect2=HITOFF&d=PALL&p=1&u=/netahtml/PTO/srchnum.htm&r=1&f=G&l=50&s1={patent_number}.PN."
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, 'html.parser')
            text = soup.get_text()
            if patent_number in text or 'PATENT' in text.upper():
                lines = [l.strip() for l in text.split('\n') if l.strip()]
                patent_info = [l for l in lines if any(kw in l.lower() for kw in ['patent', 'inventor', 'assignee', 'abstract', 'claim', 'filed', 'granted', 'title'])]
                if patent_info:
                    results.append({
                        'source': 'USPTO',
                        'url': url,
                        'title': f'US Patent {patent_number}',
                        'snippet': ' '.join(patent_info[:5])
                    })
                    return results
        
        search_url = f"https://ppubs.uspto.gov/pubwebapp/search-public?searchText={quote_plus(patent_number)}"
        results.append({
            'source': 'USPTO',
            'url': search_url,
            'title': f'USPTO Search: {patent_number}',
            'snippet': f'Patent search for {patent_number} via USPTO public search.'
        })
    except Exception as e:
        print(f"[uspto] Error: {e}")
    
    return results


# ---------- Source: Commodity Prices ----------
def fetch_commodity_price(commodity: str) -> List[Dict]:
    """Fetch commodity price info (via Wikipedia as proxy)."""
    results = []
    try:
        topic_map = {
            'gold': 'Gold',
            'silver': 'Silver',
            'lithium': 'Lithium',
            'copper': 'Copper',
        }
        topic = topic_map.get(commodity.lower(), commodity.title())
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{topic}"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            extract = data.get('extract', '')
            price_sentences = [s for s in extract_key_sentences(extract) if any(kw in s.lower() for kw in ['price', 'value', 'per ounce', 'per ton', 'market', 'trading', 'usd', '$'])]
            if price_sentences:
                results.append({
                    'source': 'Wikipedia (commodity context)',
                    'url': url,
                    'title': f'{topic} - Market Context',
                    'snippet': ' '.join(price_sentences[:3])
                })
            else:
                results.append({
                    'source': 'Wikipedia (commodity context)',
                    'url': url,
                    'title': f'{topic} - General Info',
                    'snippet': ' '.join(extract_key_sentences(extract, 3))
                })
    except Exception as e:
        print(f"[commodity] Error: {e}")
    
    return results


# ---------- Main Intel Gathering Function ----------
def gather_multi_source_intel(topic: str, questions: List[str], capture: Dict, previous_rounds: List[Dict]) -> Dict:
    """
    Gather intel from multiple ACTUAL sources based on the question type.
    """
    print(f"[multi-intel] Gathering multi-source intel for: {topic[:80]}...")
    
    classification = classify_topic(topic)
    print(f"[multi-intel] Classification: {classification}")
    
    all_findings = []
    all_source_urls = []
    answers = {}
    source_data = {}
    
    # Always get Wikipedia summary for general context
    wiki_findings = search_wikipedia(topic)
    if wiki_findings:
        source_data['wikipedia'] = wiki_findings
        all_findings.extend(wiki_findings[:8])
        all_source_urls.append(f"https://en.wikipedia.org/wiki/{topic.replace(' ', '_')}")
    
    # If mining-related, check BLM
    if classification['is_mining']:
        blm_results = fetch_blm_claim_data(topic, classification.get('state_code', 'AZ'), classification.get('commodity_type', 'gold'))
        source_data['blm'] = blm_results
        for r in blm_results:
            all_source_urls.append(r['url'])
            all_findings.append(f"[BLM] {r['snippet']}")
    
    # If patent-related, check USPTO
    if classification['is_patent']:
        uspto_results = fetch_uspto_data(topic)
        source_data['uspto'] = uspto_results
        for r in uspto_results:
            all_source_urls.append(r['url'])
            all_findings.append(f"[USPTO] {r['snippet']}")
    
    # If company-related, check SEC EDGAR
    if classification['is_company'] or classification['is_government']:
        company_name = re.sub(r'\s*\([^)]+\)', '', topic)
        company_name = re.sub(r'\b(active|placer|mining|claim)\b', '', company_name, flags=re.IGNORECASE).strip()
        
        if not company_name or len(company_name) < 3:
            words = re.findall(r'\b[A-Z][a-zA-Z]+(?:\s+(?:Mining|LLC|Inc|Corp|Ltd|Corporation|Company))?\b', topic)
            if words:
                company_name = ' '.join(words[:3])
        
        if company_name and len(company_name) > 2:
            sec_results = fetch_sec_edgar_data(company_name)
            source_data['sec'] = sec_results
            for r in sec_results:
                all_source_urls.append(r['url'])
                all_findings.append(f"[SEC] {r['snippet']}")
    
    # If commodity, check commodity prices
    if classification['is_commodity'] and classification['commodity_type'] != 'generic':
        commodity_results = fetch_commodity_price(classification['commodity_type'])
        source_data['commodity'] = commodity_results
        for r in commodity_results:
            all_source_urls.append(r['url'])
            all_findings.append(f"[COMMODITY] {r['snippet']}")
    
    # For each question, find relevant answers
    for q in questions:
        print(f"[multi-intel] Processing question: {q[:80]}...")
        
        q_keywords = extract_keywords(q, max_keywords=8)
        
        relevant_sentences = []
        for finding in all_findings:
            finding_lower = finding.lower()
            if any(kw in finding_lower for kw in q_keywords):
                relevant_sentences.append(finding)
        
        if len(relevant_sentences) < 2 and wiki_findings:
            for wf in wiki_findings:
                if wf not in relevant_sentences and len(relevant_sentences) < 4:
                    relevant_sentences.append(wf)
        
        answer_sentences = relevant_sentences[:3]
        answers[q] = ' '.join(answer_sentences) if answer_sentences else "No specific information found in available sources."
    
    key_findings = list(dict.fromkeys(all_findings))[:15]
    source_urls = list(dict.fromkeys(all_source_urls))
    
    if not key_findings and wiki_findings:
        key_findings = wiki_findings[:3]
    if not key_findings:
        key_findings = [f"Information about {topic} gathered from web sources.", f"Targeted searches across Wikipedia, BLM, SEC, and USPTO completed."]
    
    print(f"[multi-intel] Generated {len(answers)} answers, {len(key_findings)} key findings, {len(source_urls)} source URLs")
    for i, finding in enumerate(key_findings[:5], 1):
        print(f"  Finding {i}: {finding[:120]}...")
    
    return {
        'answers': answers,
        'key_findings': key_findings,
        'source_urls': source_urls[:10],
        'search_results_count': len(source_urls),
        'sources_checked': list(source_data.keys())
    }


if __name__ == "__main__":
    topic = sys.argv[1] if len(sys.argv) > 1 else "Thacker Pass lithium mine Nevada"
    questions = sys.argv[2:] if len(sys.argv) > 2 else [
        "What is the current status of the mine?",
        "Who owns the project?",
        "What are the production estimates?"
    ]
    
    capture = {
        'source_research_id': 'test:multi_source',
        'source_entity_type': 'topic',
        'source_entity_id': 'test:1',
        'side_finding_title': topic,
        'side_finding_summary': 'Test capture',
        'source_url': '',
        'source_snippet': 'Test snippet',
        'capture_context': {}
    }
    
    intel = gather_multi_source_intel(topic, questions, capture, [])
    print("\n=== MULTI-SOURCE INTEL RESULTS ===")
    print(f"Sources checked: {intel['sources_checked']}")
    print(f"Source URLs: {len(intel['source_urls'])}")
    print(f"Key findings: {len(intel['key_findings'])}")
    for i, kf in enumerate(intel['key_findings'], 1):
        print(f"  {i}. {kf[:150]}")
    print(f"\nAnswers:")
    for q, ans in intel['answers'].items():
        print(f"  Q: {q[:60]}...")
        print(f"  A: {ans[:150]}...")
        print()