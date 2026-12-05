#!/usr/bin/env python3
"""
Token Accounting Module — Daily tracking of cloud API tokens vs ecosystem-provided tokens.

Goal: Track daily token usage to measure ecosystem self-sufficiency target.
"""

import json
import os
from datetime import datetime, date, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict, field
from enum import Enum

TOKEN_LOG_DIR = Path('/home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/token_accounting')
TOKEN_LOG_DIR.mkdir(parents=True, exist_ok=True)

DAILY_LOG_FILE = TOKEN_LOG_DIR / 'daily_tokens.json'
WEEKLY_SUMMARY_FILE = TOKEN_LOG_DIR / 'weekly_summary.json'
MONTHLY_SUMMARY_FILE = TOKEN_LOG_DIR / 'monthly_summary.json'


class TokenSource(Enum):
    CLOUD_API = "cloud_api"          # OpenRouter, Anthropic, OpenAI, etc. - PAID
    ECOSYSTEM_LOCAL = "ecosystem_local"  # Local models on our hardware - FREE
    ECOSYSTEM_FREE_GATEWAY = "ecosystem_free_gateway"  # KiloCode free models - FREE
    ECOSYSTEM_TRAINED = "ecosystem_trained"  # Our fine-tuned models - FREE after training cost


@dataclass
class TokenUsage:
    timestamp: str
    date: str  # YYYY-MM-DD
    agent: str
    provider: str
    model: str
    source: str  # TokenSource enum value
    tokens_in: int
    tokens_out: int
    total_tokens: int
    cost_usd: float = 0.0
    task_id: Optional[str] = None
    deliberation_week: Optional[str] = None


@dataclass
class DailyTokenSummary:
    date: str
    cloud_tokens_in: int = 0
    cloud_tokens_out: int = 0
    cloud_total: int = 0
    cloud_cost: float = 0.0
    ecosystem_tokens_in: int = 0
    ecosystem_tokens_out: int = 0
    ecosystem_total: int = 0
    ecosystem_by_source: Dict[str, int] = field(default_factory=dict)
    total_requests: int = 0
    cloud_requests: int = 0
    ecosystem_requests: int = 0
    self_sufficiency_pct: float = 0.0  # ecosystem / (ecosystem + cloud)
    
    def calculate_sufficiency(self):
        total = self.cloud_total + self.ecosystem_total
        if total > 0:
            self.self_sufficiency_pct = round((self.ecosystem_total / total) * 100, 1)
        else:
            self.self_sufficiency_pct = 100.0 if self.ecosystem_total > 0 else 0.0


def load_daily_log() -> Dict[str, Any]:
    """Load the daily token log."""
    if DAILY_LOG_FILE.exists():
        return json.loads(DAILY_LOG_FILE.read_text())
    return {"entries": [], "daily_summaries": {}}


def save_daily_log(log: Dict[str, Any]):
    """Save the daily token log."""
    DAILY_LOG_FILE.write_text(json.dumps(log, indent=2))


def record_token_usage(
    agent: str,
    provider: str,
    model: str,
    source: TokenSource,
    tokens_in: int,
    tokens_out: int,
    cost_usd: float = 0.0,
    task_id: Optional[str] = None,
    deliberation_week: Optional[str] = None
) -> TokenUsage:
    """Record a token usage entry."""
    log = load_daily_log()
    now = datetime.now(timezone.utc)
    today = now.strftime('%Y-%m-%d')
    week_id = now.strftime('%G-W%V') if deliberation_week is None else deliberation_week
    
    entry = TokenUsage(
        timestamp=now.isoformat(),
        date=today,
        agent=agent,
        provider=provider,
        model=model,
        source=source.value,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        total_tokens=tokens_in + tokens_out,
        cost_usd=cost_usd,
        task_id=task_id,
        deliberation_week=week_id
    )
    
    log["entries"].append(asdict(entry))
    save_daily_log(log)
    
    # Update daily summary
    update_daily_summary(today)
    
    return entry


def update_daily_summary(target_date: Optional[str] = None):
    """Recalculate daily summary for a given date."""
    if target_date is None:
        target_date = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    
    log = load_daily_log()
    entries = [e for e in log["entries"] if e["date"] == target_date]
    
    summary = DailyTokenSummary(date=target_date)
    
    for entry in entries:
        summary.total_requests += 1
        if entry["source"] == TokenSource.CLOUD_API.value:
            summary.cloud_tokens_in += entry["tokens_in"]
            summary.cloud_tokens_out += entry["tokens_out"]
            summary.cloud_total += entry["total_tokens"]
            summary.cloud_cost += entry.get("cost_usd", 0.0)
            summary.cloud_requests += 1
        else:
            summary.ecosystem_tokens_in += entry["tokens_in"]
            summary.ecosystem_tokens_out += entry["tokens_out"]
            summary.ecosystem_total += entry["total_tokens"]
            summary.ecosystem_requests += 1
            src = entry["source"]
            summary.ecosystem_by_source[src] = summary.ecosystem_by_source.get(src, 0) + entry["total_tokens"]
    
    summary.calculate_sufficiency()
    
    log["daily_summaries"][target_date] = asdict(summary)
    save_daily_log(log)
    
    return summary


def get_daily_summary(target_date: Optional[str] = None) -> Optional[DailyTokenSummary]:
    """Get daily summary for a date."""
    if target_date is None:
        target_date = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    
    log = load_daily_log()
    if target_date in log.get("daily_summaries", {}):
        return DailyTokenSummary(**log["daily_summaries"][target_date])
    
    # Recalculate if missing
    return update_daily_summary(target_date)


def get_weekly_summary(week_id: Optional[str] = None) -> Dict[str, Any]:
    """Get or calculate weekly summary."""
    if week_id is None:
        week_id = datetime.now(timezone.utc).strftime('%G-W%V')
    
    log = load_daily_log()
    if "weekly_summaries" not in log:
        log["weekly_summaries"] = {}
    
    if week_id in log["weekly_summaries"]:
        return log["weekly_summaries"][week_id]
    
    # Calculate from daily summaries
    start_date = datetime.strptime(week_id + '-1', '%G-W%V-%u').replace(tzinfo=timezone.utc)
    end_date = start_date + timedelta(days=6)
    
    weekly = {
        "week_id": week_id,
        "start_date": start_date.strftime('%Y-%m-%d'),
        "end_date": end_date.strftime('%Y-%m-%d'),
        "total_cloud_tokens": 0,
        "total_cloud_cost": 0.0,
        "total_ecosystem_tokens": 0,
        "total_requests": 0,
        "daily_breakdown": {},
        "avg_self_sufficiency": 0.0,
        "target_met_days": 0,  # days where self_sufficiency >= 80%
        "agents": {}
    }
    
    sufficiency_sum = 0
    days_with_data = 0
    
    current = start_date
    while current <= end_date:
        date_str = current.strftime('%Y-%m-%d')
        daily = get_daily_summary(date_str)
        if daily:
            weekly["daily_breakdown"][date_str] = asdict(daily)
            weekly["total_cloud_tokens"] += daily.cloud_total
            weekly["total_cloud_cost"] += daily.cloud_cost
            weekly["total_ecosystem_tokens"] += daily.ecosystem_total
            weekly["total_requests"] += daily.total_requests
            
            sufficiency_sum += daily.self_sufficiency_pct
            days_with_data += 1
            
            if daily.self_sufficiency_pct >= 80:
                weekly["target_met_days"] += 1
            
            # Aggregate by agent
            day_entries = [e for e in log["entries"] if e["date"] == date_str]
            for entry in day_entries:
                agent = entry["agent"]
                if agent not in weekly["agents"]:
                    weekly["agents"][agent] = {"cloud_tokens": 0, "ecosystem_tokens": 0, "cost": 0.0}
                if entry["source"] == TokenSource.CLOUD_API.value:
                    weekly["agents"][agent]["cloud_tokens"] += entry["total_tokens"]
                    weekly["agents"][agent]["cost"] += entry.get("cost_usd", 0.0)
                else:
                    weekly["agents"][agent]["ecosystem_tokens"] += entry["total_tokens"]
        
        current += timedelta(days=1)
    
    if days_with_data > 0:
        weekly["avg_self_sufficiency"] = round(sufficiency_sum / days_with_data, 1)
    
    log["weekly_summaries"][week_id] = weekly
    save_daily_log(log)
    
    return weekly


def get_monthly_summary(year_month: Optional[str] = None) -> Dict[str, Any]:
    """Get or calculate monthly summary (YYYY-MM format)."""
    if year_month is None:
        year_month = datetime.now(timezone.utc).strftime('%Y-%m')
    
    log = load_daily_log()
    if "monthly_summaries" not in log:
        log["monthly_summaries"] = {}
    
    if year_month in log["monthly_summaries"]:
        return log["monthly_summaries"][year_month]
    
    # Calculate from weekly summaries
    year, month = map(int, year_month.split('-'))
    start = datetime(year, month, 1, tzinfo=timezone.utc)
    if month == 12:
        end = datetime(year + 1, 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
    else:
        end = datetime(year, month + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
    
    monthly = {
        "year_month": year_month,
        "total_cloud_tokens": 0,
        "total_cloud_cost": 0.0,
        "total_ecosystem_tokens": 0,
        "total_requests": 0,
        "weekly_breakdown": {},
        "avg_self_sufficiency": 0.0,
        "ecosystem_generation_target": 0  # tokens we need to generate to hit 80%
    }
    
    sufficiency_sum = 0
    weeks_with_data = 0
    
    current = start
    while current <= end:
        week_id = current.strftime('%G-W%V')
        weekly = get_weekly_summary(week_id)
        if weekly.get("daily_breakdown"):
            monthly["weekly_breakdown"][week_id] = weekly
            monthly["total_cloud_tokens"] += weekly["total_cloud_tokens"]
            monthly["total_cloud_cost"] += weekly["total_cloud_cost"]
            monthly["total_ecosystem_tokens"] += weekly["total_ecosystem_tokens"]
            monthly["total_requests"] += weekly["total_requests"]
            
            if weekly["avg_self_sufficiency"] > 0:
                sufficiency_sum += weekly["avg_self_sufficiency"]
                weeks_with_data += 1
        
        current += timedelta(weeks=1)
    
    if weeks_with_data > 0:
        monthly["avg_self_sufficiency"] = round(sufficiency_sum / weeks_with_data, 1)
    
    # Calculate ecosystem generation target for 80% self-sufficiency
    total = monthly["total_cloud_tokens"] + monthly["total_ecosystem_tokens"]
    if total > 0:
        target_ecosystem = total * 0.8
        if monthly["total_ecosystem_tokens"] < target_ecosystem:
            monthly["ecosystem_generation_target"] = int(target_ecosystem - monthly["total_ecosystem_tokens"])
    
    log["monthly_summaries"][year_month] = monthly
    save_daily_log(log)
    
    return monthly


def format_daily_report(target_date: Optional[str] = None) -> str:
    """Format a human-readable daily token report."""
    summary = get_daily_summary(target_date)
    if not summary:
        return f"No token data for {target_date or 'today'}"
    
    date_str = summary.date
    total = summary.cloud_total + summary.ecosystem_total
    
    report = f"""# Daily Token Accounting — {date_str}

## Summary
- **Total Tokens**: {total:,} ({summary.total_requests} requests)
- **Cloud API Tokens**: {summary.cloud_total:,} (${summary.cloud_cost:.4f})
- **Ecosystem Tokens**: {summary.ecosystem_total:,} (FREE)
- **Self-Sufficiency**: {summary.self_sufficiency_pct}% {'✅ TARGET MET' if summary.self_sufficiency_pct >= 80 else '❌ BELOW TARGET'}

## Cloud API Breakdown
- Input: {summary.cloud_tokens_in:,}
- Output: {summary.cloud_tokens_out:,}
- Cost: ${summary.cloud_cost:.4f}
- Requests: {summary.cloud_requests}

## Ecosystem Breakdown
- Input: {summary.ecosystem_tokens_in:,}
- Output: {summary.ecosystem_tokens_out:,}
- Requests: {summary.ecosystem_requests}
- By Source: {', '.join(f'{k}: {v:,}' for k, v in summary.ecosystem_by_source.items()) or 'None'}

## Target Analysis
"""
    if summary.self_sufficiency_pct < 80:
        needed = summary.cloud_total * 0.8 / 0.2 - summary.ecosystem_total if summary.cloud_total > 0 else 0
        report += f"- Need **{int(needed):,} more ecosystem tokens** to reach 80% self-sufficiency\n"
        report += f"- Current ratio: {summary.ecosystem_total:,} / {total:,} = {summary.self_sufficiency_pct}%\n"
    else:
        report += f"- ✅ Self-sufficiency target (80%) **ACHIEVED**\n"
        report += f"- Surplus: {summary.ecosystem_total - summary.cloud_total * 4:,} ecosystem tokens above minimum\n"
    
    return report


def format_weekly_report(week_id: Optional[str] = None) -> str:
    """Format a human-readable weekly token report."""
    weekly = get_weekly_summary(week_id)
    
    total = weekly["total_cloud_tokens"] + weekly["total_ecosystem_tokens"]
    
    report = f"""# Weekly Token Accounting — {weekly['week_id']} ({weekly['start_date']} to {weekly['end_date']})

## Summary
- **Total Tokens**: {total:,} ({weekly['total_requests']} requests)
- **Cloud API Tokens**: {weekly['total_cloud_tokens']:,} (${weekly['total_cloud_cost']:.4f})
- **Ecosystem Tokens**: {weekly['total_ecosystem_tokens']:,} (FREE)
- **Avg Self-Sufficiency**: {weekly['avg_self_sufficiency']}% {'✅' if weekly['avg_self_sufficiency'] >= 80 else '❌'}
- **Days ≥80%**: {weekly['target_met_days']}/7

## Agent Breakdown
"""
    for agent, data in weekly["agents"].items():
        agent_total = data["cloud_tokens"] + data["ecosystem_tokens"]
        pct = (data["ecosystem_tokens"] / agent_total * 100) if agent_total > 0 else 0
        report += f"- **{agent}**: {agent_total:,} total ({data['ecosystem_tokens']:,} ecosystem = {pct:.1f}%), Cloud cost: ${data['cost']:.4f}\n"
    
    report += "\n## Daily Breakdown\n"
    for date_str, daily in weekly["daily_breakdown"].items():
        mark = "✅" if daily["self_sufficiency_pct"] >= 80 else "❌"
        report += f"- {date_str}: {daily['cloud_total']:,} cloud / {daily['ecosystem_total']:,} eco = {daily['self_sufficiency_pct']}% {mark}\n"
    
    return report


def format_monthly_report(year_month: Optional[str] = None) -> str:
    """Format a human-readable monthly token report."""
    monthly = get_monthly_summary(year_month)
    
    total = monthly["total_cloud_tokens"] + monthly["total_ecosystem_tokens"]
    
    report = f"""# Monthly Token Accounting — {monthly['year_month']}

## Summary
- **Total Tokens**: {total:,} ({monthly['total_requests']} requests)
- **Cloud API Tokens**: {monthly['total_cloud_tokens']:,} (${monthly['total_cloud_cost']:.4f})
- **Ecosystem Tokens**: {monthly['total_ecosystem_tokens']:,} (FREE)
- **Avg Self-Sufficiency**: {monthly['avg_self_sufficiency']}% {'✅' if monthly['avg_self_sufficiency'] >= 80 else '❌'}

## Ecosystem Generation Target
"""
    if monthly["ecosystem_generation_target"] > 0:
        report += f"- Need to generate **{monthly['ecosystem_generation_target']:,} more ecosystem tokens/month** to hit 80% self-sufficiency\n"
        report += f"- Current: {monthly['total_ecosystem_tokens']:,} / Needed: {int((monthly['total_cloud_tokens'] + monthly['total_ecosystem_tokens']) * 0.8):,}\n"
    else:
        report += f"- ✅ 80% self-sufficiency **ACHIEVED** for this month\n"
    
    report += "\n## Weekly Breakdown\n"
    for week_id, weekly in monthly["weekly_breakdown"].items():
        report += f"- {week_id}: {weekly['total_cloud_tokens']:,} cloud / {weekly['total_ecosystem_tokens']:,} eco = {weekly['avg_self_sufficiency']}%\n"
    
    return report


# Provider cost estimation (rough, per 1K tokens)
PROVIDER_COSTS = {
    "openrouter": {"input": 0.00015, "output": 0.0006},  # Gemini 2.5 Flash approx
    "anthropic": {"input": 0.003, "output": 0.015},       # Claude Sonnet 4 approx
    "openai": {"input": 0.005, "output": 0.015},          # GPT-4o approx
    "custom:deepseek": {"input": 0.00014, "output": 0.00028},  # DeepSeek
    "kilocode": {"input": 0.0, "output": 0.0},             # Free models
}


def estimate_cost(provider: str, tokens_in: int, tokens_out: int) -> float:
    """Estimate cost for a provider call."""
    provider_key = provider.lower().replace("custom:", "custom_")
    if provider_key in PROVIDER_COSTS:
        rates = PROVIDER_COSTS[provider_key]
        return (tokens_in / 1000) * rates["input"] + (tokens_out / 1000) * rates["output"]
    return 0.0


def get_source_for_provider(provider: str) -> TokenSource:
    """Map provider to token source."""
    provider_lower = provider.lower()
    if "kilocode" in provider_lower:
        return TokenSource.ECOSYSTEM_FREE_GATEWAY
    elif "deepseek" in provider_lower or "custom" in provider_lower:
        return TokenSource.CLOUD_API
    elif "openrouter" in provider_lower or "anthropic" in provider_lower or "openai" in provider_lower:
        return TokenSource.CLOUD_API
    else:
        # Default to cloud for unknown
        return TokenSource.CLOUD_API


def record_deliberation_tokens(
    task_id: str,
    agent_results: Dict[str, Any],
    week_id: str,
    provider: str = "parallel_delegation",
    model: str = "multi-agent"
):
    """Wrapper to record token usage from deliberation results.
    
    Since delegate_task doesn't return token counts directly,
    we estimate based on output length.
    """
    # Use local functions instead of importing to avoid circular import
    for agent, result in agent_results.items():
        output = result.get('position', result.get('full_output', '')) if isinstance(result, dict) else str(result)
        # Estimate tokens: ~4 chars per token
        estimated_tokens = len(output) // 4
        tokens_in = estimated_tokens // 3  # rough estimate
        tokens_out = estimated_tokens - tokens_in
        
        source = get_source_for_provider(provider)
        record_token_usage(
            agent=agent,
            provider=provider,
            model=model,
            source=source,
            tokens_in=max(1, tokens_in),
            tokens_out=max(1, tokens_out),
            task_id=task_id,
            deliberation_week=week_id
        )

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 token_accounting.py <command> [args]")
        print("Commands: record, daily, weekly, monthly, summary")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "record":
        # record <agent> <provider> <model> <source> <tokens_in> <tokens_out> [cost]
        if len(sys.argv) < 8:
            print("Usage: record <agent> <provider> <model> <source> <tokens_in> <tokens_out> [cost]")
            sys.exit(1)
        source_map = {
            "cloud": TokenSource.CLOUD_API,
            "local": TokenSource.ECOSYSTEM_LOCAL,
            "free_gateway": TokenSource.ECOSYSTEM_FREE_GATEWAY,
            "trained": TokenSource.ECOSYSTEM_TRAINED,
        }
        entry = record_token_usage(
            sys.argv[2], sys.argv[3], sys.argv[4],
            source_map[sys.argv[5]],
            int(sys.argv[6]), int(sys.argv[7]),
            float(sys.argv[8]) if len(sys.argv) > 8 else 0.0
        )
        print(f"Recorded: {entry.agent} {entry.provider} {entry.total_tokens} tokens (${entry.cost_usd:.4f})")
    
    elif cmd == "daily":
        print(format_daily_report(sys.argv[2] if len(sys.argv) > 2 else None))
    
    elif cmd == "weekly":
        print(format_weekly_report(sys.argv[2] if len(sys.argv) > 2 else None))
    
    elif cmd == "monthly":
        print(format_monthly_report(sys.argv[2] if len(sys.argv) > 2 else None))
    
    elif cmd == "summary":
        # Print today, this week, this month
        print(format_daily_report())
        print("\n" + "="*60 + "\n")
        print(format_weekly_report())
        print("\n" + "="*60 + "\n")
        print(format_monthly_report())
    
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)