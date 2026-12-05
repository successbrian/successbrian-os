#!/usr/bin/env python3
"""
Fallback Chain Verification Script

Tests latency, success rates, and capability parity across fallback chains.
Run periodically to validate routing configuration.
"""

import asyncio
import json
import os
import sys
import time
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Optional

import aiohttp

@dataclass
class ProviderTest:
    provider: str
    model: str
    endpoint: str
    tier: str  # "A" or "B"
    position: int  # 0 = primary, 1 = first fallback, etc.
    latency_ms: float = 0
    success: bool = False
    error: str = ""
    tokens_used: int = 0
    cost_usd: float = 0

@dataclass
class ChainResult:
    agent: str
    tier: str
    chain: List[ProviderTest]
    total_latency_ms: float
    success_at_position: Optional[int]
    all_failed: bool

class FallbackChainVerifier:
    def __init__(self, config_path: str = "model_routing.yaml"):
        self.config = self.load_config(config_path)
        self.results: List[ChainResult] = []
    
    def load_config(self, path: str) -> dict:
        import yaml
        try:
            with open(path) as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            return self.default_config()
    
    def default_config(self) -> dict:
        return {
            "tiers": {
                "tier_a": {
                    "chain": [
                        {"provider": "kilo-paid", "model": "nemotron-3-ultra-550b", "timeout": 15},
                        {"provider": "kilo-paid", "model": "deepseek-v3", "timeout": 15},
                        {"provider": "kilo-paid", "model": "gemini-2.0-flash", "timeout": 15},
                        {"provider": "local-vllm", "model": "nemotron-3-ultra-4bit", "timeout": 30},
                    ]
                },
                "tier_b": {
                    "chain": [
                        {"provider": "kilo-free", "model": "poolside/laguna-m.1:free", "timeout": 30},
                        {"provider": "kilo-free", "model": "deepseek-v3", "timeout": 30},
                        {"provider": "kilo-free", "model": "nemotron-3-ultra-550b", "timeout": 30},
                        {"provider": "kilo-free", "model": "gemini-2.0-flash", "timeout": 30},
                        {"provider": "local-vllm", "model": "gemma-4-12b-4bit", "timeout": 60},
                    ]
                }
            },
            "endpoints": {
                "kilo-paid": "https://api.kilo.ai/api/gateway",
                "kilo-free": "https://api.kilo.ai/api/gateway",
                "local-vllm": "http://localhost:8000/v1",
            },
            "test_prompt": "Respond with exactly: OK",
            "max_tokens": 10,
        }
    
    def get_headers(self, provider: str) -> dict:
        if provider.startswith("kilo"):
            key = os.getenv(f"KILOCODE_API_KEY_{provider.upper().replace('-', '_')}", "")
            if not key:
                key = os.getenv("KILOCODE_API_KEY", "")
            return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        elif provider == "local-vllm":
            return {"Content-Type": "application/json"}
        return {"Content-Type": "application/json"}
    
    async def test_provider(self, session: aiohttp.ClientSession, test: ProviderTest) -> ProviderTest:
        endpoint = self.config["endpoints"].get(test.provider)
        if not endpoint:
            test.error = f"Unknown provider: {test.provider}"
            return test
        
        url = f"{endpoint}/chat/completions"
        payload = {
            "model": test.model,
            "messages": [{"role": "user", "content": self.config["test_prompt"]}],
            "max_tokens": self.config["max_tokens"],
            "temperature": 0,
        }
        
        start = time.perf_counter()
        try:
            async with session.post(
                url,
                headers=self.get_headers(test.provider),
                json=payload,
                timeout=aiohttp.ClientTimeout(total=test.timeout)
            ) as resp:
                test.latency_ms = (time.perf_counter() - start) * 1000
                
                if resp.status == 200:
                    data = await resp.json()
                    content = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                    test.success = content == "OK"
                    test.tokens_used = data.get("usage", {}).get("total_tokens", 0)
                    
                    # Estimate cost (rough)
                    if test.provider == "kilo-paid":
                        test.cost_usd = test.tokens_used * 0.000001  # ~$1/M tokens
                    elif test.provider == "local-vllm":
                        test.cost_usd = 0
                    else:
                        test.cost_usd = 0  # Free tier
                else:
                    error_text = await resp.text()
                    test.error = f"HTTP {resp.status}: {error_text[:200]}"
                    test.success = False
                    
        except asyncio.TimeoutError:
            test.latency_ms = test.timeout * 1000
            test.error = f"Timeout after {test.timeout}s"
            test.success = False
        except Exception as e:
            test.latency_ms = (time.perf_counter() - start) * 1000
            test.error = f"{type(e).__name__}: {e}"
            test.success = False
        
        return test
    
    async def test_chain(self, agent: str, tier: str) -> ChainResult:
        tier_key = f"tier_{tier.lower()}"
        chain_config = self.config["tiers"].get(tier_key, {}).get("chain", [])
        
        tests = [
            ProviderTest(
                provider=hop["provider"],
                model=hop["model"],
                endpoint=self.config["endpoints"].get(hop["provider"], ""),
                tier=tier,
                position=i,
            )
            for i, hop in enumerate(chain_config)
        ]
        
        async with aiohttp.ClientSession() as session:
            for test in tests:
                test = await self.test_provider(session, test)
                if test.success:
                    break  # Stop at first success
        
        total_latency = sum(t.latency_ms for t in tests)
        success_pos = next((i for i, t in enumerate(tests) if t.success), None)
        
        return ChainResult(
            agent=agent,
            tier=tier,
            chain=tests,
            total_latency_ms=total_latency,
            success_at_position=success_pos,
            all_failed=all(not t.success for t in tests)
        )
    
    async def run_all(self):
        agents = {
            "tier_a": ["altair", "meghan-gamma", "dealsdesk"],
            "tier_b": ["oliabo-lead", "real-estate-lead", "lyra", "meghan-assist-1", "meghan-assist-2", "blog-specialist"]
        }
        
        for tier, agent_list in agents.items():
            tier_name = tier.replace("tier_", "").upper()
            for agent in agent_list:
                print(f"Testing {agent} ({tier_name})...")
                result = await self.test_chain(agent, tier_name)
                self.results.append(result)
                status = "✅" if not result.all_failed else "❌"
                pos = result.success_at_position
                print(f"  {status} Success at position {pos}, total latency: {result.total_latency_ms:.0f}ms")
                for t in result.chain:
                    s = "✅" if t.success else "❌"
                    print(f"    {s} [{t.position}] {t.provider}/{t.model}: {t.latency_ms:.0f}ms {t.error or ''}")
        
        self.print_summary()
        self.save_results()
    
    def print_summary(self):
        print("\n" + "="*60)
        print("FALLBACK CHAIN VERIFICATION SUMMARY")
        print("="*60)
        
        for r in self.results:
            print(f"\n{r.agent} (Tier {r.tier}):")
            print(f"  Total latency: {r.total_latency_ms:.0f}ms")
            print(f"  Success at: {r.success_at_position if r.success_at_position is not None else 'N/A'}")
            print(f"  All failed: {r.all_failed}")
            
            for t in r.chain:
                s = "✅" if t.success else "❌"
                print(f"  {s} Hop {t.position}: {t.provider}/{t.model} — {t.latency_ms:.0f}ms, ${t.cost_usd:.6f}")
        
        # Alert checks
        alerts = []
        for r in self.results:
            if r.all_failed:
                alerts.append(f"⚠️  {r.agent}: ALL PROVIDERS FAILED")
            elif r.success_at_position and r.success_at_position > 0:
                alerts.append(f"⚠️  {r.agent}: Fell back to hop {r.success_at_position}")
            if r.total_latency_ms > (30000 if r.tier == "A" else 120000):
                alerts.append(f"⚠️  {r.agent}: Latency {r.total_latency_ms:.0f}ms exceeds budget")
        
        if alerts:
            print("\n🚨 ALERTS:")
            for a in alerts:
                print(f"  {a}")
        else:
            print("\n✅ All chains healthy")
    
    def save_results(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = {
            "timestamp": timestamp,
            "results": [
                {
                    "agent": r.agent,
                    "tier": r.tier,
                    "total_latency_ms": r.total_latency_ms,
                    "success_at_position": r.success_at_position,
                    "all_failed": r.all_failed,
                    "chain": [asdict(t) for t in r.chain]
                }
                for r in self.results
            ]
        }
        
        os.makedirs("verification_logs", exist_ok=True)
        path = f"verification_logs/fallback_chain_{timestamp}.json"
        with open(path, "w") as f:
            json.dump(output, f, indent=2)
        print(f"\n📝 Results saved to {path}")

async def main():
    verifier = FallbackChainVerifier()
    await verifier.run_all()

if __name__ == "__main__":
    asyncio.run(main())