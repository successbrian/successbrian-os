#!/usr/bin/env python3
"""
Free LLM Router for AI Agents
No API keys required where providers allow. Designed for AI agents and automation scripts.
"""

import os
import json
import asyncio
import aiohttp
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Model:
    id: str
    name: str
    provider: str
    tier: str
    context_window: int = 0
    capabilities: List[str] = field(default_factory=list)
    description: str = ""
    is_free: bool = True
    requires_key: bool = False
    base_url: str = ""


@dataclass
class ChatMessage:
    role: str
    content: str


@dataclass
class ChatResponse:
    content: str
    model: str
    provider: str
    usage: Dict[str, int] = field(default_factory=dict)
    finish_reason: str = ""


class FreeLLMRouter:
    """
    Free LLM Router for AI Agents
    - No API keys required where providers allow
    - Automatic fallback across providers
    - Designed for AI agents and automation scripts
    """

    PROVIDERS = {
        "kilo": {
            "base_url": "https://gateway.kilocode.ai/v1",
            "requires_key": False,
            "models": {
                "kilo-auto/free": {"id": "kilo-auto/free", "name": "Kilo Auto", "context_window": 32768, "capabilities": ["chat","code","reasoning"], "description": "Auto-routes to best free model", "is_free": True, "requires_key": False, "base_url": "https://gateway.kilocode.ai/v1"},
                "openrouter/free": {"id": "openrouter/free", "name": "OpenRouter Free", "context_window": 32768, "capabilities": ["chat","code"], "description": "Routes to best free on OpenRouter", "is_free": True, "requires_key": False, "base_url": "https://gateway.kilocode.ai/v1"},
                "nvidia/nemotron-3-ultra:free": {"id": "nvidia/nemotron-3-ultra:free", "name": "Nemotron 3 Ultra", "context_window": 1000000, "capabilities": ["chat","code","reasoning","long_context"], "description": "1M context. NVIDIA logs prompts.", "is_free": True, "requires_key": False, "base_url": "https://gateway.kilocode.ai/v1"},
                "nvidia/nemotron-3-super:free": {"id": "nvidia/nemotron-3-super:free", "name": "Nemotron 3 Super", "context_window": 128000, "capabilities": ["chat","code","reasoning"]},
                "inclusionai/ling-3.0-flash:free": {"id": "inclusionai/ling-3.0-flash:free", "name": "Ling 3.0 Flash", "context_window": 32768, "capabilities": ["chat","code","reasoning","agentic"]},
                "poolside/laguna-s-2.1:free": {"id": "poolside/laguna-s-2.1:free", "name": "Laguna S 2.1", "context_window": 32768, "capabilities": ["code","chat"]},
                "poolside/laguna-xs-2.1:free": {"id": "poolside/laguna-xs-2.1:free", "name": "Laguna XS 2.1", "context_window": 32768, "capabilities": ["code","chat"]},
                "tencent/hy3:free": {"id": "tencent/hy3:free", "name": "Hy3", "context_window": 32768, "capabilities": ["chat","code","reasoning","agentic"]},
                "inclusionai/ling-2.6-1t:free": {"id": "inclusionai/ling-2.6-1t:free", "name": "Ling 2.6 1T", "context_window": 32768, "capabilities": ["chat","code","reasoning","thinking"]},
                "inclusionai/ling-2.6-flash:free": {"id": "inclusionai/ling-2.6-flash:free", "name": "Ling 2.6 Flash", "context_window": 32768, "capabilities": ["chat","code"]},
                "google/gemma-4-26b-a4b:free": {"id": "google/gemma-4-26b-a4b:free", "name": "Gemma 4 26B A4B", "context_window": 32768, "capabilities": ["chat","code"]},
                "stepfun/step-3.7-flash:free": {"id": "stepfun/step-3.7-flash:free", "name": "Step 3.7 Flash", "context_window": 32768, "capabilities": ["chat","code"]},
            }
        },
        "openrouter": {
            "base_url": "https://openrouter.ai/api/v1",
            "requires_key": True,
            "models": {
                "openrouter/free": {"id": "openrouter/free", "name": "OpenRouter Free", "context_window": 32768, "capabilities": ["chat","code"], "description": "Routes to best free on OpenRouter", "is_free": True, "requires_key": True, "base_url": "https://openrouter.ai/api/v1"},
                "meta-llama/llama-3.3-70b-instruct:free": {"id": "meta-llama/llama-3.3-70b-instruct:free", "name": "Llama 3.3 70B", "context_window": 128000, "capabilities": ["chat","code","reasoning"]},
                "deepseek/deepseek-r1:free": {"id": "deepseek/deepseek-r1:free", "name": "DeepSeek R1", "context_window": 163840, "capabilities": ["chat","code","reasoning"]},
                "qwen/qwen-2.5-coder-32b-instruct:free": {"id": "qwen/qwen-2.5-coder-32b-instruct:free", "name": "Qwen 2.5 Coder 32B", "context_window": 32768, "capabilities": ["code","chat"]},
            }
        },
        "groq": {
            "base_url": "https://api.groq.com/openai/v1",
            "requires_key": True,
            "models": {
                "groq/llama-3.3-70b-versatile": {"id": "groq/llama-3.3-70b-versatile", "name": "Llama 3.3 70B", "context_window": 131072, "capabilities": ["chat","code","reasoning"]},
                "groq/llama-3.1-8b-instant": {"id": "groq/llama-3.1-8b-instant", "name": "Llama 3.1 8B", "context_window": 131072, "capabilities": ["chat","code"]},
                "groq/qwen-2.5-72b-instruct": {"id": "groq/qwen-2.5-72b-instruct", "name": "Qwen 2.5 72B", "context_window": 32768, "capabilities": ["chat","code"]},
                "groq/deepseek-r1-distill-llama-70b": {"id": "groq/deepseek-r1-distill-llama-70b", "name": "DeepSeek R1 Distill 70B", "context_window": 131072, "capabilities": ["chat","code","reasoning"]},
            }
        },
        "google_ai": {
            "base_url": "https://generativelanguage.googleapis.com/v1beta",
            "requires_key": True,
            "models": {
                "gemini-2.5-flash": {"id": "gemini-2.5-flash", "name": "Gemini 2.5 Flash", "context_window": 1000000, "capabilities": ["chat","code","reasoning","long_context"]},
                "gemini-2.5-flash-lite": {"id": "gemini-2.5-flash-lite", "name": "Gemini 2.5 Flash Lite", "context_window": 1000000, "capabilities": ["chat","code"]},
                "gemini-1.5-flash": {"id": "gemini-1.5-flash", "name": "Gemini 1.5 Flash", "context_window": 1000000, "capabilities": ["chat","code"]},
            }
        },
        "cloudflare": {
            "base_url": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run",
            "requires_key": True,
            "requires_account": True,
            "models": {
                "cloudflare/llama-4-scout": {"id": "cloudflare/llama-4-scout", "name": "Llama 4 Scout", "context_window": 10000000, "capabilities": ["chat","code"]},
                "cloudflare/mistral-small-3.1-24b": {"id": "cloudflare/mistral-small-3.1-24b", "name": "Mistral Small 3.1 24B", "context_window": 32768, "capabilities": ["chat","code"]},
                "cloudflare/qwen-3": {"id": "cloudflare/qwen-3", "name": "Qwen 3", "context_window": 32768, "capabilities": ["chat","code"]},
            }
        },
        "deepseek": {
            "base_url": "https://api.deepseek.com/v1",
            "requires_key": True,
            "models": {
                "deepseek/deepseek-chat": {"id": "deepseek/deepseek-chat", "name": "DeepSeek V3", "context_window": 64000, "capabilities": ["chat","code","reasoning"]},
                "deepseek/deepseek-reasoner": {"id": "deepseek/deepseek-reasoner", "name": "DeepSeek R1", "context_window": 64000, "capabilities": ["chat","code","reasoning"]},
            }
        },
        "google_antigravity": {
            "base_url": "https://antigravity.googleapis.com/v1",
            "requires_key": True,
            "models": {
                "google/antigravity-lite": {"id": "google/antigravity-lite", "name": "Antigravity Lite", "context_window": 1000000, "capabilities": ["chat","code","reasoning"]},
            }
        },
    }

    def __init__(self):
        # Load all models
        self._models: Dict[str, Dict] = {}
        for provider, config in self.PROVIDERS.items():
            for model_id, model in config["models"].items():
                model["provider"] = provider
                model["provider_config"] = self.PROVIDERS[provider]
                model["requires_key"] = config.get("requires_key", False)
                self._models[model_id] = model

        # Fallback chains
        self.fallback_chains = {
            "kilo-auto/free": ["openrouter/free", "groq/llama-3.3-70b-versatile", "gemini-2.5-flash"],
            "openrouter/free": ["kilo-auto/free", "groq/llama-3.3-70b-versatile", "gemini-2.5-flash"],
            "nvidia/nemotron-3-ultra:free": ["gemini-2.5-flash", "openrouter/free"],
            "groq/llama-3.3-70b-versatile": ["kilo-auto/free", "openrouter/free", "gemini-2.5-flash"],
            "gemini-2.5-flash": ["groq/llama-3.3-70b-versatile", "kilo-auto/free"],
            "deepseek/deepseek-r1:free": ["gemini-2.5-flash", "kilo-auto/free"],
            "cloudflare/llama-4-scout": ["gemini-2.5-flash", "openrouter/free"],
        }

        # Priority for auto-selection
        self.auto_priority = [
            "kilo-auto/free",
            "openrouter/free",
            "groq/llama-3.3-70b-versatile",
            "gemini-2.5-flash",
            "nvidia/nemotron-3-ultra:free",
        ]

        # Load API keys from environment
        self._provider_keys = {
            "openrouter": os.getenv("OPENROUTER_API_KEY"),
            "groq": os.getenv("GROQ_API_KEY"),
            "google_ai": os.getenv("GEMINI_API_KEY"),
            "cloudflare": os.getenv("CLOUDFLARE_API_TOKEN"),
            "deepseek": os.getenv("DEEPSEEK_API_KEY"),
        }
        self._cloudflare_account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")

        # Build model registry
        self._models: Dict[str, Dict] = {}
        for provider, config in self.PROVIDERS.items():
            for model_id, model in config["models"].items():
                model["provider"] = provider
                model["provider_config"] = self.PROVIDERS[provider]
                model["requires_key"] = config.get("requires_key", False)
                self._models[model_id] = model

        # Runtime state
        self._session: Optional[aiohttp.ClientSession] = None
        self._provider_sessions: Dict[str, aiohttp.ClientSession] = {}
        self._provider_keys = {
            "openrouter": os.getenv("OPENROUTER_API_KEY"),
            "groq": os.getenv("GROQ_API_KEY"),
            "google_ai": os.getenv("GEMINI_API_KEY"),
            "cloudflare": os.getenv("CLOUDFLARE_API_TOKEN"),
            "deepseek": os.getenv("DEEPSEEK_API_KEY"),
        }
        self._cloudflare_account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        self._session: Optional[aiohttp.ClientSession] = None
        self._provider_sessions: Dict[str, aiohttp.ClientSession] = {}

    async def __aenter__(self):
        self._session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def close(self):
        for sess in self._provider_sessions.values():
            if not sess.closed:
                await sess.close()

    @property
    def models(self) -> Dict[str, Dict]:
        return self._models

    def list_models(self, free_only: bool = True, capability: str = None, provider: str = None, no_key_only: bool = False) -> List[Dict]:
        models = []
        for m in self._models.values():
            if free_only and not m.get("is_free", True):
                continue
            if capability and capability not in m.get("capabilities", []):
                continue
            if provider and m.get("provider") != provider:
                continue
            if no_key_only and m.get("requires_key", False):
                continue
            models.append(m)
        return models

    def get_available_providers(self) -> List[str]:
        available = []
        for provider, config in self.PROVIDERS.items():
            if config.get("requires_key") and not os.getenv(f"{provider.upper()}_API_KEY".replace("-", "_")):
                continue
            if provider == "cloudflare" and not os.getenv("CLOUDFLARE_ACCOUNT_ID"):
                continue
            available.append(provider)
        return available

    def select_best_model(self, capability: str = None, prefer_no_key: bool = True, context_needed: int = 0) -> Optional[Dict]:
        candidates = self.list_models(free_only=True, capability=capability, no_key_only=prefer_no_key)
        if not candidates:
            candidates = self.list_models(free_only=True, capability=capability)
        if not candidates:
            return None

        candidates = [m for m in candidates if m.get("context_window", 0) >= context_needed or context_needed == 0]
        if not candidates:
            return None

        def score(m):
            score = 0
            if not m.get("requires_key", False):
                score += 100
            score += min(m.get("context_window", 0) / 1000, 100)
            try:
                idx = self.auto_priority.index(m["id"])
                score += (len(self.auto_priority) - idx) * 10
            except ValueError:
                pass
            return score

        return max(candidates, key=score)

    def get_model(self, model_id: str) -> Optional[Dict]:
        return self._models.get(model_id)

    def list_models_simple(self, free_only: bool = True, capability: str = None, provider: str = None, no_key_only: bool = False) -> List[Dict]:
        return self.list_models(free_only, capability, provider, no_key_only)

    async def _get_session(self, provider: str) -> aiohttp.ClientSession:
        if provider not in self._provider_sessions or self._provider_sessions[provider].closed:
            headers = {"Content-Type": "application/json"}
            key = os.getenv(f"{provider.upper()}_API_KEY".replace("-", "_"))
            if key:
                headers["Authorization"] = f"Bearer {key}"
            self._provider_sessions[provider] = aiohttp.ClientSession(headers=headers)
        return self._provider_sessions[provider]

    def _build_url(self, model: Dict) -> str:
        provider = model.get("provider", "kilo")
        config = self.PROVIDERS.get(provider, {})
        url = model.get("base_url") or config.get("base_url", "")
        if provider == "cloudflare":
            account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
            if account_id:
                url = url.replace("{account_id}", account_id)
        return url

    def _get_headers(self, provider: str) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        key = os.getenv(f"{provider.upper()}_API_KEY".replace("-", "_"))
        if key:
            headers["Authorization"] = f"Bearer {key}"
        return headers

    async def _request(self, model: Dict, payload: Dict) -> Dict:
        provider = model.get("provider", "kilo")
        session = await self._get_session(provider)
        url = self._build_url(model)
        headers = self._get_headers(provider)

        async with self._provider_sessions[provider].post(url, json=payload, headers=headers) as resp:
            if resp.status == 429:
                raise aiohttp.ClientError("Rate limited")
            resp.raise_for_status()
            return await resp.json()

    async def chat(self, messages: List[Dict], model_id: str = None, temperature: float = 0.3, max_tokens: int = None, **kwargs) -> Dict:
        model_id = model_id or self.select_best_model().get("id", "kilo-auto/free")
        model = self._models.get(model_id)
        if not model:
            raise ValueError(f"Model not found: {model_id}")

        payload = {
            "model": model.get("id", model_id),
            "messages": messages,
            "temperature": temperature,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens

        data = await self._request(model, payload)
        choice = data["choices"][0]
        return {
            "content": choice["message"]["content"],
            "model": data.get("model", model_id),
            "provider": model.get("provider", "unknown"),
            "usage": data.get("usage", {}),
            "finish_reason": choice.get("finish_reason", "stop")
        }

    async def chat_with_fallback(self, messages: List[Dict], primary_model: str = None, **kwargs) -> Dict:
        primary_model = primary_model or self.select_best_model().get("id", "kilo-auto/free")
        chain = self.fallback_chains.get(primary_model, [primary_model] + self.auto_priority)

        last_error = None
        for model_id in chain:
            if model_id not in self._models:
                continue
            model = self._models.get(model_id)
            if model and model.get("requires_key") and not os.getenv(f"{model['provider'].upper()}_API_KEY".replace("-", "_")):
                continue
            try:
                logger.info(f"Trying model: {model_id}")
                return await self.chat(messages, model_id=model_id)
            except Exception as e:
                logger.warning(f"Model {model_id} failed: {e}")
                last_error = e
                continue
        raise RuntimeError(f"All models in fallback chain failed: {last_error}")

    async def quick_chat(self, prompt: str, model_id: str = None, system_prompt: str = "You are a helpful coding assistant.", **kwargs) -> str:
        messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}]
        response = await self.chat_with_fallback(messages, model_id)
        return response.get("content", "")

    async def code_review(self, code: str, model_id: str = None, focus: str = "bugs, performance, style") -> str:
        prompt = f"Review this code for {focus}:\n\n```python\n{code}\n```"
        return await self.quick_chat(prompt, model_id=model_id, system_prompt="You are an expert code reviewer.")

    async def explain_code(self, code: str, model_id: str = None, detail: str = "medium") -> str:
        prompt = f"Explain this code ({detail} detail):\n\n```python\n{code}\n```"
        return await self.quick_chat(prompt, model_id=model_id, system_prompt="You are an expert programmer explaining code.")

    async def generate_code(self, spec: str, model_id: str = None, language: str = "python") -> str:
        prompt = f"Generate {language} code for: {spec}"
        return await self.quick_chat(prompt, model_id=model_id, system_prompt=f"You are an expert {language} programmer.")

    async def close(self):
        for sess in self._provider_sessions.values():
            if not sess.closed:
                await sess.close()


# Sync wrapper for scripts
class SyncRouter:
    def __init__(self):
        self._router = None

    def __enter__(self):
        self._router = FreeLLMRouter()
        return self._router

    def __exit__(self, *args):
        asyncio.get_event_loop().run_until_complete(self._router.close())

    def quick_chat(self, prompt: str, model_id: str = None, **kwargs) -> str:
        return asyncio.get_event_loop().run_until_complete(self._router.quick_chat(prompt, model_id, **kwargs))

    def code_review(self, code: str, model_id: str = None, **kwargs) -> str:
        return asyncio.get_event_loop().run_until_complete(self._router.code_review(code, model_id, **kwargs))

    def chat_with_fallback(self, messages: List[Dict], model_id: str = None, **kwargs) -> Dict:
        return asyncio.get_event_loop().run_until_complete(self._router.chat_with_fallback(messages, model_id, **kwargs))

    def list_models(self, *args, **kwargs):
        return self._router.list_models(*args, **kwargs)

    def select_best_model(self, *args, **kwargs):
        return self._router.select_best_model(*args, **kwargs)

    def close(self):
        asyncio.get_event_loop().run_until_complete(self._router.close())