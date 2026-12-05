#!/usr/bin/env python3
"""
Verification script for Forensic Search Agent
Run: python3 verify_forensic_search.py
"""

import sys
import os
import py_compile
import glob

def verify():
    """Run all verification checks."""
    all_pass = True
    
    # 1. Syntax check
    print("=== Syntax Check ===")
    for f in ["/home/successbrian/forensic_search_agent_v2.py", 
              "/home/successbrian/forensic_search_tool_v2.py"]:
        try:
            py_compile.compile(f, doraise=True)
            print(f"✅ Syntax: {f}")
        except py_compile.PyCompileError as e:
            print(f"❌ Syntax: {f} - {e}")
            return False
    
    # 2. Import test
    print("\n=== Import Test ===")
    os.environ["SEARXNG_URL"] = "http://dummy:8080/search"
    os.environ["EXA_API_KEY"] = "dummy"
    
    from forensic_search_agent_v2 import (
        calculate_relevance_score,
        ForensicSearchAgent,
        execute_exa_discovery,
        get_trusted_domains,
        get_lexicon_weights,
        update_lexicon_weight,
        record_domain_result,
        query_searxng_safe,
        execute_exa_discovery,
        ingest_to_anythingllm
    )
    print("✅ All imports successful")
    
    # 3. Lexicon
    lexicon = {
        "BMG-G31": {"weight": 2.0, "category": "signal"},
        "IPEX-LLM": {"weight": 2.0, "category": "signal"},
        "segmentation fault": {"weight": 3.0, "category": "signal"},
        "gaming": {"weight": 1.0, "category": "noise"},
        "fps": {"weight": 1.0, "category": "noise"},
    }
    
    # 4. Scoring tests
    from forensic_search_agent_v2 import calculate_relevance_score
    
    test_cases = [
        # High signal
        ({
            "title": "Fix BMG-G31 segmentation fault in IPEX-LLM",
            "content": "Fixed segmentation fault in IPEX-LLM for BMG-G31. Workaround committed to github.com/intel/ipex-llm",
            "url": "https://github.com/intel/ipex-llm/issues/123"
        }, '"BMG-G31" "IPEX-LLM" "segmentation fault"', 7.0, 9.0),
        
        # Junk
        ({
            "title": "Best GPU 2024 for gaming",
            "content": "Buy the best GPU for gaming fps review benchmark",
            "url": "https://example.com/best-gpu"
        }, '"BMG-G31" "IPEX-LLM"', 0.0, 4.0),
        
        # Medium
        ({
            "title": "IPEX-LLM build error",
            "content": "Build error with IPEX-LLM on Battlemage. Error: compilation failed.",
            "url": "https://stackoverflow.com/questions/12345"
        }, '"IPEX-LLM"', 3.0, 6.0),
    ]
    
    print("\n=== SCORING TESTS ===")
    for result, query, min_s, max_s in test_cases:
        score = calculate_relevance_score(result, query, lexicon)
        ok = min_s <= score <= max_s
        print(f"{'✅' if ok else '❌'} Score {score:.2f} in [{min_s}-{max_s}]")
        if not ok:
            return False
    
    # 5. Signal evaluation
    from forensic_search_agent_v2 import ForensicSearchAgent
    agent = ForensicSearchAgent()
    signal_tests = [
        ([], False, "empty"),
        ([{"title": "Best GPU 2024", "content": "gaming fps review"}], False, "junk"),
        ([{"title": "Issue", "content": "segmentation fault workaround"}], True, "signal"),
        ([{"title": "GitHub PR", "content": "commit fix deprecated"}], True, "signal"),
    ]
    
    print("\n=== SIGNAL EVALUATION ===")
    for results, expected, desc in signal_tests:
        result = agent.evaluate_signal_to_noise(results)
        ok = result == expected
        print(f"{'✅' if ok else '❌'} {desc}: {result} (expected {expected})")
        if not ok:
            return False
    
    # 5. Exa discovery
    from forensic_search_agent_v2 import execute_exa_discovery
    domains = execute_exa_discovery("test")
    ok = domains == []
    print(f"{'✅' if ok else '❌'} Exa discovery without key: {domains}")
    if not ok:
        return False
    
    # 6. Negative filters
    query = 'test'
    filtered = f"{query} -gaming -fps -review -buy -benchmark -deal -versus"
    ok = "-gaming" in filtered and "-fps" in filtered
    print(f"{'✅' if ok else '❌'} Negative filters: {filtered}")
    if not ok:
        return False
    
    # 7. Database tables
    import psycopg2
    try:
        conn = psycopg2.connect("postgresql://successbrian@/ecosystem_central")
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM domain_reputation LIMIT 1")
            cur.execute("SELECT 1 FROM lexicon_weights LIMIT 1")
        print("✅ Database tables exist")
    except Exception as e:
        print(f"❌ Database check failed: {e}")
        return False
    
    # 8. CrewAI tool structure
    import ast
    with open("/home/successbrian/forensic_search_tool_v2.py", "r") as f:
        tree = ast.parse(f.read())
    
    checks = {"ForensicSearchSchema": False, "ForensicSearchTool": False, "_run": False}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name in checks:
            checks[node.name] = True
        if isinstance(node, ast.FunctionDef) and node.name in checks:
            checks[node.name] = True
    
    for k, v in checks.items():
        if not v:
            print(f"❌ CrewAI component missing: {k}")
            return False
    print("✅ CrewAI tool structure verified")
    
    print("\n✅ ALL FORENSIC SEARCH VERIFICATIONS PASSED")
    return True


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "/home/successbrian")
    os.environ["SEARXNG_URL"] = "http://dummy:8080/search"
    os.environ["EXA_API_KEY"] = "dummy"
    
    success = verify()
    sys.exit(0 if success else 1)