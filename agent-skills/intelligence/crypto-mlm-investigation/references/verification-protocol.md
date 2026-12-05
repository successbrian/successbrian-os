---
protocol: Standard Crypto MLM Verification Test
version: 1.0
cost: <$20 USDT
time: 72-96 hours
risk: Low (fresh wallet, no recruitment)
---

# Standard Verification Protocol for Crypto Yield Programs

## Purpose
Low-cost, high-signal test to determine if a crypto yield program's advertised returns are mechanically real or activity-gated illusions. Run BEFORE any significant deposit or recruitment.

## Prerequisites
- Fresh wallet (MetaMask/Trust Wallet) with NO prior interaction with the target platform
- Fresh email (ProtonMail/Tutanota) with NO ties to existing accounts
- Minimum deposit amount (typically 10-50 USDT)
- Ability to wait 72-96 hours without logging in

## Phase 1: Passive Yield Accrual Test (72 hours)
**Tests**: Does yield accrue automatically, or is it gated behind daily activity?

### Steps:
1. Go directly to platform URL (NO referral parameters)
2. Create account using fresh email
3. Deposit EXACTLY the minimum amount (e.g., 10 USDT)
4. **DO NOT LOG IN, DO NOT CHECK BALANCE, DO NOT CLICK ANYTHING FOR 72 HOURS**
   - No daily clicks
   - No dashboard views
   - No Telegram/Discord interaction
   - No referral activity
5. After 72 hours, log in and check balance

### Evaluation Criteria:
| Result | Interpretation |
|--------|----------------|
| Balance increased ≥0.25% net (e.g., 10 USDT → 10.025+) | **PASS**: Passive yield crediting works |
| Balance ≤10.00 USDT OR requires click to see earnings | **FAIL**: Yield is breakage-dependent or non-existent |
| Balance decreased (fees only) | **FAIL**: Negative carry |

> **Why this works**: If arbitrage/trading bot worked as claimed, yield should accrue continuously regardless of user activity. Failure proves the yield is either non-existent or gated behind activity (breakage mechanism).

## Phase 2: Daily-Click Requirement Test (5 days)
**Tests**: Is daily activity mandatory for yield accrual?

### Steps:
1. Reset to clean state (withdraw or fresh deposit if needed)
2. **Days 1-4**: Log in once daily at SAME TIME, click "Daily Reward"/"Check-in" button immediately
   - Record: time of click, balance before/after
3. **Day 5**: Log in at SAME TIME but **DO NOT CLICK**
   - Wait 24 hours, then check balance
4. Compare Day 4 vs Day 5 earnings

### Evaluation Criteria:
| Result | Interpretation |
|--------|----------------|
| Days 1-4: consistent yield after click; Day 5: $0 yield | **PASS**: Click is mandatory (breakage confirmed) |
| Day 5 shows yield despite no click | **FAIL**: Click not enforced (inconsistent) |
| Days 1-4 show inconsistent/no yield despite clicks | **FAIL**: System broken or fake |

## Phase 3: Withdrawal Reliability Test (72 hours)
**Tests**: Can you actually get your money out?

### Steps:
1. After Phase 2, withdraw SMALLEST possible amount (e.g., 5-10 USDT) to FRESH wallet
2. Record exact withdrawal request time
3. Wait 72 hours (platform's stated max processing time)
4. Check external wallet for arrival

### Evaluation Criteria:
| Result | Interpretation |
|--------|----------------|
| Funds arrive within 72h, amount = requested minus only stated fee (e.g., 5 USDT → 4.85 USDT @ 3% fee) | **PASS**: Withdrawal works as advertised |
| Delay >72h, extra fees, account lock, refusal | **FAIL**: Operator-controlled liquidity, withdrawal blocking confirmed |
| Partial arrival, unexplained deductions | **FAIL**: Hidden fees or manipulation |

## Overall Interpretation Matrix

| Phase 1 | Phase 2 | Phase 3 | Verdict |
|---------|---------|---------|---------|
| PASS | PASS (click required) | PASS | **Yield real but breakage-gated** — treat as high-risk, not passive |
| FAIL | PASS (click required) | FAIL | **CONFIRMED SCAM** — no real yield, withdrawals blocked |
| FAIL | FAIL | FAIL | **CONFIRMED SCAM** — completely fake |
| PASS | FAIL (click not required) | PASS | **Unusual** — investigate further (possible legitimate but poorly designed) |

## Safety Rules
- NEVER use referral links for testing
- NEVER test with more than minimum deposit
- NEVER share test wallet with anyone
- If ANY phase fails, DO NOT deposit more, DO NOT recruit
- Document everything with timestamps and screenshots

## Common Failure Patterns to Watch For
- "Yield appears only after clicking dashboard"
- "Withdrawal pending >72h with no explanation"
- "Account locked after withdrawal attempt"
- "Additional verification required for withdrawal (KYC, referral count, etc.)"
- "Minimum withdrawal higher than advertised"
- "Fee higher than advertised"

## Documentation Template
```
Platform: [Name]
Test Date: [Date]
Deposit: [Amount] [Token] to [Address]
Phase 1 Result: [PASS/FAIL] - Balance after 72h: [Amount]
Phase 2 Result: [PASS/FAIL] - Day 4 yield: [Amount], Day 5 yield: [Amount]
Phase 3 Result: [PASS/FAIL] - Withdrawn: [Amount], Received: [Amount], Time: [Hours]
Overall Verdict: [AVOID / HIGH-RISK / NEEDS MORE TESTING]
Notes: [Any anomalies, error messages, support interactions]
```