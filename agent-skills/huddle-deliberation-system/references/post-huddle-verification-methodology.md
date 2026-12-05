# Post-Huddle Verification Methodology

**Date:** Aug 16, 2026
**Origin:** Session verification of enhanced huddle protocol

---

## Verification Script Pattern

```python
#!/usr/bin/env python3
"""
Ad-hoc verification of enhanced huddle protocol (v2)
Tests: MEMORY.md update, knowledge_bridge broadcast, agent_dreams write, followup detection
"""

def test_memory_update():
    """Test MEMORY.md read/write/append"""
    agent = "trafficstreemz"
    original = load_profile_memory(agent)
    
    test_learnings = [
        "DECISION [test-topic]: Test decision 1",
        "TASK [test-topic] for trafficstreemz: Test task 1"
    ]
    update_agent_memory(agent, test_learnings, "test-topic")
    
    updated = load_profile_memory(agent)
    assert "Huddle Learning: test-topic" in updated
    assert "Test decision 1" in updated
    assert "Test task 1" in updated
    print("✅ MEMORY.md update works")
    return True

def test_extract_learnings():
    """Test learning extraction from history"""
    history = [
        {"agent": "altair", "content": "DECISION: Fix the gateway\nTASK: Kill zombies", "round": 1},
        {"agent": "trafficstreemz", "content": "DECISION: Add webinar schedule", "round": 1},
    ]
    learnings = extract_huddle_learnings("test-id", "altair", "trafficstreemz", "gateway-fix", history)
    assert "DECISION [gateway-fix]: Fix the gateway" in learnings
    assert "TASK [gateway-fix] for altair: Kill zombies" in learnings
    assert "DECISION [gateway-fix]: Add webinar schedule" in learnings
    print("✅ Learning extraction works")
    return True

def test_followup_detection():
    """Test cross-VP followup detection"""
    decisions = ["DECISION: Update GHT pricing for trafficstreemz"]
    tasks = ["TASK for trafficstreemz: Coordinate with dealsdesk on hardware pricing"]
    followups = detect_followup_huddles("altair", "trafficstreemz", "pricing", decisions, tasks)
    assert any(f["with"] == "dealsdesk" for f in followups)
    print("✅ Followup detection works")
    return True

def test_knowledge_bridge():
    """Test knowledge_bridge broadcast (requires DB)"""
    try:
        broadcast_knowledge_bridge(
            "altair", 
            ["trafficstreemz", "dealsdesk"], 
            "test-broadcast",
            ["Test learning"],
            ["Test decision"],
            ["Test task"]
        )
        print("✅ knowledge_bridge broadcast works")
        return True
    except Exception as e:
        print(f"⚠️ knowledge_bridge: {e}")
        return False

def test_agent_dreams():
    """Test agent_dreams write (requires DB)"""
    try:
        write_agent_dream(
            "altair",
            "test-dream",
            ["Test learning"],
            ["Test decision"],
            ["Test task"],
            "trafficstreemz"
        )
        print("✅ agent_dreams write works")
        return True
    except Exception as e:
        print(f"⚠️ agent_dreams: {e}")
        return False

if __name__ == "__main__":
    print("=== Ad-hoc Verification: Enhanced Huddle Protocol ===\n")
    
    results = []
    results.append(("Memory update", test_memory_update()))
    results.append(("Learning extraction", test_extract_learnings()))
    results.append(("Followup detection", test_followup_detection()))
    results.append(("Knowledge bridge", test_knowledge_bridge()))
    results.append(("Agent dreams", test_agent_dreams()))
    
    print("\n=== Summary ===")
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"  {name}: {status}")
    
    all_pass = all(p for _, p in results)
    print(f"\nOverall: {'ALL PASS' if all_pass else 'SOME FAILED'}")
    sys.exit(0 if all_pass else 1)
```

---

## Manual Verification Queries

### Check MEMORY.md updates
```bash
cat ~/.hermes/profiles/altair/MEMORY.md | tail -20
cat ~/.hermes/profiles/trafficstreemz/MEMORY.md
```

### Check knowledge_bridge (altair DB)
```sql
SELECT * FROM public.knowledge_bridge 
WHERE source IN ('altair', 'trafficstreemz') 
ORDER BY created_at DESC LIMIT 5;
```

### Check agent_dreams (altair DB)
```sql
SELECT agent, category, title, created_at 
FROM public.agent_dreams 
WHERE agent IN ('altair', 'trafficstreemz') 
ORDER BY created_at DESC LIMIT 5;
```

---

## Expected Results After Successful Huddle

| Component | Verification |
|-----------|--------------|
| MEMORY.md (both agents) | Contains "## Huddle Learning: {topic} ({timestamp})" section |
| knowledge_bridge | 1 row per agent + 1 'all' broadcast, message contains decisions/tasks |
| agent_dreams | 2 new rows (one per agent), category='huddle', key_findings=JSONB |
| followup detection | Console prints "FOLLOWUP_HUDDLES_NEEDED: [...]" if cross-VP keywords found |

---

## Common Failure Modes

| Failure | Cause | Fix |
|---------|-------|-----|
| `column "source_agent" does not exist` | Wrong schema for altair.knowledge_bridge | Use `target, source, message` columns |
| `invalid input syntax for type integer` | training_topic is INTEGER not VARCHAR | Pass `None` or integer |
| `key_findings` not JSONB | Table expects JSONB | Use `json.dumps()` |
| MEMORY.md not updated | File path wrong | Use `~/.hermes/profiles/{agent}/MEMORY.md` |
| knowledge_bridge empty | Connected to wrong DB | Use altair DB, not ecosystem_central |

---

## Related Skills
- `huddle-deliberation-system` — parent skill
- `huddle-system` — script implementation
- `meghan-ceo-dream-cycle` — consumes agent_dreams