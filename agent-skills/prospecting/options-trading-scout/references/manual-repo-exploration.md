# Manual High-Value Repo Exploration for Options Trading Scout

## When to Use This Technique
Use when automated GitHub search angles yield limited results (<5 quality prospects per cycle) or when targeting known high-value ecosystems in the options/trading space.

## Core Principle
Instead of broad keyword searches, manually identify and explore specific high-value repositories known to attract options traders, quant developers, and trading strategy creators.

## High-Value Target Ecosystems

### 1. Algorithmic Trading Platforms
- **QuantConnect/lean-cli** - Open-source algorithmic trading engine
  - Look for contributors with Gmail/ICLOUD emails (not noreply/@quantconnect.com)
  - Check commit authors from recent activity (last 30-60 days)
  - Examine contributors page for active developers
- **TradeStation, ThinkOrSwim, NinjaTrader SDK repos** - When available
- **Backtesting libraries** (backtrader, zipline, quantstats)

### 2. Options-Specific SDKs & Libraries
- **tastytrade SDKs** (python, js, etc.) - High yield in prior cycles
- **OptionStratLib, OptionStack, or similar options analysis tools**
- **Broker API wrappers** (Alpaca, Interactive Brokers, Tradier, etc.) with options support

### 3. Trading Strategy & Education Repos
- **Wheel strategy implementations** (look for Python/JS versions)
- **Covered call screener/analyzer tools**
- **Theta gang / premium selling strategy repositories**
- **Volatility trading & VIX strategy implementations**

## Extraction Workflow

### Step 1: Identify Target Repos
Maintain a list of known high-value repos (update quarterly):
```
quant_trading_platforms = [
    "QuantConnect/lean-cli",
    "alpacahq/options-wheel", 
    "tastytrade/tastytrade-sdk-python",
    "joaquinbejar/OptionStratLib",
    "nutechsystems/nautilus_trader"
]
```

### Step 2: Extract Contributors (Low API Cost)
```bash
# Get contributors (cached, minimal API usage)
curl -s "https://api.github.com/repos/OWNER/REPO/contributors?per_page=100" | \
  jq -r '.[] | select(.contributions > 10) | .login' | \
  while read user; do
    # Get user email via events or public info
    curl -s "https://api.github.com/users/$user/events/public?per_page=1" | \
      jq -r '.[] | select(.type == "PushEvent") | .actor.login' | \
      xargs -I {} curl -s "https://api.github.com/users/{}" | \
      jq -r '.email // ""' | \
      grep -v "noreply" | \
      grep "@" | \
      head -1
  done
```

### Step 3: Extract Recent Commit Authors
```bash
# Get recent commits (better for active contributors)
curl -s "https://api.github.com/repos/OWNER/REPO/commits?since=$(date -d '30 days ago' +%Y-%m-%d)&per_page=50" | \
  jq -r '.[] | select(.commit.author.email | contains("@") and test("gmail.com|icloud.com|proton.me|yahoo.com")) | 
         "\(.commit.author.name) <\(.commit.author.email)>"' | \
  sort -u
```

### Step 4: Validate & Filter
Apply standard options-scout validation:
- Block corporate domains (@tastytrade.com, @quantconnect.com, @github.com, etc.)
- Block noreply and bot-like emails
- Validate names have 2+ tokens, no digits, no handle/brand tokens
- Deduplicate against existing prospects

## Yield Expectations
- **QuantConnect/lean-cli**: 2-5 quality prospects per examination
- **Tastytrade SDKs**: 1-3 prospects (historically high yield)
- **Specialized options repos**: 1-2 prospects each
- **Total per cycle**: 5-15 prospects when targeting 3-5 high-value repos

## Best Practices
1. **Rotate targets** - Don't examine the same repo every cycle (wait 2-3 cycles)
2. **Focus on recent activity** - Prioritize repos with commits in last 30-60 days
3. **Check contributor pages** - Often reveals active contributors not in recent commits
4. **Verify via multiple sources** - Cross-reference commits, contributors, and issues/PRs
5. **Document findings** - Note which repos yielded prospects for future targeting

## Integration with Standard Workflow
This technique complements (does not replace) the standard 3-phase workflow:
- Use as Phase 1.5 between HARVEST and DRAIN when standard search yields <5 prospects
- Or run as a separate weekly "deep dive" cycle targeting 3-5 known high-value repos
- Results feed into the same DRAIN → VERIFY pipeline

## Example: QuantConnect/lean-cli Examination (Aug 2026)
Examined QuantConnect/lean-cli (324★) yielded:
- Jasper van Merle <jaspervmerle@gmail.com> (contributor: jmerle)
- Ronit Jain <rjra2611@gmail.com> (contributor: rjra2611)  
- Louis Szeto <hke0073@icloud.com> (contributor: LouisSzeto)
- Adalyat Nazirov <aenazirov@gmail.com> (commit author)
- Josue Nina <josue.nina.ponce@gmail.com> (commit author)

All validated as options-trading prospects via standard filters.