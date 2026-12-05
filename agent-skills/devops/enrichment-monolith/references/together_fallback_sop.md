# SOP-TOGETHER-001: Together AI Fallback Authorization

**Version:** 2026-08-09  
**Classification:** RESTRICTED — Cost Control  
**Owner:** Enrichment Specialist / Altair  

---

## 1. AUTHORIZATION MATRIX

| Request Type | Approver | Max Spend | Duration |
|--------------|----------|-----------|----------|
| LoRA Fine-tuning | Meghan (CEO) | $50/run | 24 hrs |
| Async Batch | Altair (VP Infra) | $10/run | 4 hrs |
| Emergency Inference | Brian (Human) | $20/incident | 1 hr |

**NO EXCEPTIONS.** All Together AI spend requires explicit approval logged in `altair.together_auth_log`.

---

## 2. APPROVED USE CASES (ONLY)

| Use Case | Model | Max Tokens | Est. Cost | Approval |
|----------|-------|------------|-----------|----------|
| **LoRA Fine-tuning** | Llama 3.1 70B / Mixtral 8x7B | 50K-200K train | ~$15-50 | Meghan |
| **Async Batch (50% off)** | MiniMax M2.7 / Llama 3.1 70B | 100K-1M async | ~$5-50 | Altair |
| **LoRA Inference (fine-tuned)** | Your fine-tuned model | 10K-100K/day | ~$1-10 | Altair |

---

## 3. EXPLICITLY PROHIBITED

| Action | Reason | Alternative |
|--------|--------|-------------|
| Direct DeepSeek R1 inference | $3/$7 per 1M | **Local R1 32B** |
| Direct DeepSeek V3 inference | $0.60/$1.70 | **Local V3** or **DeepSeek API direct** |
| Llama 3.3 70B inference | $0.88/M | **Groq Free** |
| General chat/completion | Too expensive | **Groq/Gemini Free** |

---

## 4. REQUEST WORKFLOW

```mermaid
graph TD
    A[Agent needs Together AI] --> B{Use Case?}
    B -->|LoRA Fine-tune| C[Submit to Meghan]
    B -->|Async Batch| C[Submit to Altair]
    B -->|Other| D[REJECT - Use Free Tier]
    C --> E{Approved?}
    E -->|Yes| F[Create Time-Bound API Key]
    E -->|No| G[Log Rejection]
    F --> H[Execute with Monitoring]
    H --> I[Log Spend to Knowledge Bridge]
    I --> J[Auto-expire Key]
```

---

## 5. MONITORING & ALERTS

```python
# /home/successbrian/scripts/together_monitor.py
TOGETHER_MONITOR_CONFIG = {
    "daily_spend_limit": 5.0,           # $5/day hard cap
    "hourly_spike_threshold": 2.0,      # $2/hr spike
    "auto_kill_threshold": 10.0,        # $10 auto-revoke
    "alert_channels": [
        "altair.knowledge_bridge",
        "meghan-alpha",
        "brian-telegram"
    ],
    "auto_revoke_on_threshold": True,
    "key_ttl_hours": 4,                 # Max key lifetime
}
```

---

## 5. KEY MANAGEMENT

```python
# Auto-expiring Together AI keys
def create_together_key(use_case: str, approver: str, duration_hours: int = 4) -> str:
    """Create time-bounded Together AI API key."""
    key_name = f"together-{use_case}-{datetime.now().strftime('%Y%m%d-%H%M')}"
    # Via Together API or dashboard
    key = together_client.keys.create(
        name=key_name,
        expires_at=datetime.now() + timedelta(hours=duration_hours),
        metadata={
            "use_case": use_case,
            "approver": approver,
            "created_by": "enrichment-monolith"
        }
    )
    # Log to knowledge bridge
    kb_insert("enrichment-monolith", "altair", 
              f"Together Key Created: {key_name}",
              f"Use case: {use_case}, Approver: {approver}, TTL: {duration_hours}h",
              "important")
    return key.api_key

def revoke_together_key(key_id: str, reason: str):
    together_client.keys.revoke(key_id)
    kb_insert("enrichment-monolith", "altair",
              f"Together Key Revoked: {key_id}",
              f"Reason: {reason}", "important")
```

---

## 6. SPEND TRACKING (Knowledge Bridge)

```sql
-- Every Together AI cycle logs to:
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('enrichment-monolith', 'altair', 
        'Together AI Spend Report',
        'Cycle: {cycle}, Spend: ${spend}, Use Case: {use_case}, Model: {model}, Tokens: {tokens}',
        'routine');
```

---

## 7. EMERGENCY OVERRIDE

Only **Brian** can authorize emergency Together AI inference:

```
Command: /together emergency "reason" "model" "max_spend"
Example: /together emergency "CRM logic generation failed on free tier" "minimax-m2.7" "5.00"
```

Logs to: `altair.knowledge_bridge` (critical), Telegram Brian, Meghan.