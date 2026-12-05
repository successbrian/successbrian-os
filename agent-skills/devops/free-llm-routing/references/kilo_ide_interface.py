#!/usr/bin/env python3
"""
Kilo-Specific IDE Interface — Programmatic model selection and usage for Kilo Gateway.
Mimics IDE model picker functionality for automation scripts.
"""

import os
import json
import asyncio
import aiohttp
from typing import List, Dict, Any, Optional, AsyncGenerator
from dataclasses import dataclass, field
from enum import Enum
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelTier(Enum):
    FREE = "free"
    PAID = "paid"
    AUTO = "auto"


@dataclass
class KiloModel:
    id: str
    name: str
    provider: str
    tier: ModelTier
    context_window: int = 0
    capabilities: List[str] = field(default_factory=list)
    description: str = ""
    is_free: bool = True
    requires_key: bool = False
    base_url: str = ""


@dataclass
class ChatMessage:
    role: str  # system, user, assistant
    content: str


@dataclass
class ChatResponse:
    content: str
    model: str
    usage: Dict[str, int] = field(default_factory=dict)
    finish_reason: str = ""


class KiloIDEInterface:
    """
    Programmatic interface mimicking IDE model picker.
    Allows listing, selecting, and using free models via Kilo Gateway.
    """

    KNOWN_FREE_MODELS = {
        "kilo-auto/free": KiloModel(
            id="kilo-auto/free",
            name="Kilo Auto",
            provider="kilo",
            tier=ModelTier.AUTO,
            context_window=32768,
            capabilities=["chat", "code", "reasoning"],
            description="Auto-routes to best free model",
            is_free=True,
            endpoint="kilo-auto/free"
        ),
        "openrouter/free": KiloModel(
            id="openrouter/free",
            name="OpenRouter Free",
            provider="kilo",
            tier=ModelTier.AUTO,
            context_window=32768,
            capabilities=["chat", "code"],
            description="Routes to best free on OpenRouter",
            is_free=True,
            endpoint="openrouter/free"
        ),
        "nvidia/nemotron-3-ultra:free": KiloModel(
            id="nvidia/nemotron-3-ultra:free",
            name="Nemotron 3 Ultra",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=1000000,
            capabilities=["chat", "code", "reasoning", "long_context"],
            description="1M token context window. NVIDIA logs prompts.",
            is_free=True,
            endpoint="nvidia/nemotron-3-ultra:free"
        ),
        "nvidia/nemotron-3-super:free": KiloModel(
            id="nvidia/nemotron-3-super:free",
            name="Nemotron 3 Super",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=128000,
            capabilities=["chat", "code", "reasoning"],
            description="NVIDIA logs prompts.",
            is_free=True,
            endpoint="nvidia/nemotron-3-super:free"
        ),
        "inclusionai/ling-3.0-flash:free": KiloModel(
            id="inclusionai/ling-3.0-flash:free",
            name="Ling 3.0 Flash",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["chat", "code", "reasoning", "agentic"],
            description="124B MoE for production-scale agentic inference",
            is_free=True,
            endpoint="inclusionai/ling-3.0-flash:free"
        ),
        "poolside/laguna-s-2.1:free": KiloModel(
            id="poolside/laguna-s-2.1:free",
            name="Laguna S 2.1",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["code", "chat"],
            description="Latest coding agent model from Poolside",
            is_free=True,
            endpoint="poolside/laguna-s-2.1:free"
        ),
        "poolside/laguna-xs-2.1:free": KiloModel(
            id="poolside/laguna-xs-2.1:free",
            name="Laguna XS 2.1",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["code", "chat"],
            description="Lightweight coding model from Poolside",
            is_free=True,
            endpoint="poolside/laguna-xs-2.1:free"
        ),
        "tencent/hy3:free": KiloModel(
            id="tencent/hy3:free",
            name="Hy3",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["chat", "code", "reasoning", "agentic"],
            description="High-efficiency MoE for agentic workflows",
            is_free=True,
            endpoint="tencent/hy3:free"
        ),
        "inclusionai/ling-2.6-1t:free": KiloModel(
            id="inclusionai/ling-2.6-1t:free",
            name="Ling 2.6 1T",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["chat", "code", "reasoning", "thinking"],
            description="1T parameter thinking model (63B active)",
            is_free=True,
            endpoint="inclusionai/ling-2.6-1t:free"
        ),
        "inclusionai/ling-2.6-flash:free": KiloModel(
            id="inclusionai/ling-2.6-flash:free",
            name="Ling 2.6 Flash",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["chat", "code"],
            description="Instant instruct model, high token efficiency",
            is_free=True,
            endpoint="inclusionai/ling-2.6-flash:free"
        ),
        "google/gemma-4-26b-a4b:free": KiloModel(
            id="google/gemma-4-26b-a4b:free",
            name="Gemma 4 26B A4B",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["chat", "code"],
            description="Balanced open-weight model",
            is_free=True,
            endpoint="google/gemma-4-26b-a4b:free"
        ),
        "stepfun/step-3.7-flash:free": KiloModel(
            id="stepfun/step-3.7-flash:free",
            name="Step 3.7 Flash",
            provider="kilo",
            tier=ModelTier.FREE,
            context_window=32768,
            capabilities=["chat", "code"],
            description="Fast flash model from StepFun",
            is_free=True,
            endpoint="stepfun/step-3.7-flash:free"
        ),
    }

    def __init__(
        self,
        api_key: str = None,
        base_url: str = "https://gateway.kilocode.ai/v1",
        timeout: int = 60,
        auto_refresh: bool = True
    ):
        self.api_key = api_key or os.getenv("KILO_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.auto_refresh = auto_refresh

        self._models: Dict[str, KiloModel] = {}
        self._selected_model: Optional[KiloModel] = None
        self._session: Optional[aiohttp.ClientSession] = None
        self._model_cache_time: float = 0

        # Load known free models
        self._models.update(self.KNOWN_FREE_MODELS)

    async def __aenter__(self):
        await self._ensure_session()
        if self.auto_refresh:
            await self.refresh_models()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def _ensure_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            self._session = aiohttp.ClientSession(
                headers=headers,
                timeout=self.timeout
            )
        return self._session

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()

    async def refresh_models(self) -> List[KiloModel]:
        """Fetch available models from gateway (if endpoint supports it)."""
        try:
            async with self._session.get(f"{self.base_url}/models") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    for m in data.get("data", []):
                        model_id = m.get("id", "")
                        if model_id and model_id not in self._models:
                            self._models[model_id] = KiloModel(
                                id=model_id,
                                name=m.get("name", model_id),
                                provider=m.get("owned_by", "Unknown"),
                                tier=ModelTier.FREE if ":free" in model_id else ModelTier.PAID,
                                context_window=m.get("context_length", 32768),
                                is_free=":free" in model_id,
                                endpoint=model_id
                            )
            logger.info(f"Refreshed models: {len(self._models)} total")
        except Exception as e:
            logger.warning(f"Could not fetch models from gateway: {e}")

        return list(self._models.values())

    def list_models(
        self,
        tier: Optional[ModelTier] = None,
        capability: Optional[str] = None,
        free_only: bool = True
    ) -> List[KiloModel]:
        """List models like IDE model picker with filters."""
        models = list(self._models.values())

        if free_only:
            models = [m for m in models if m.is_free]

        if tier:
            models = [m for m in models if m.tier == tier]

        if capability:
            models = [m for m in models if capability in m.capabilities]

        # Sort: AUTO tier first, then by context window descending
        models.sort(key=lambda m: (m.tier != ModelTier.AUTO, -m.context_window))

        return models

    def select_model(self, model_id: str) -> bool:
        """Select a model like clicking in IDE model picker."""
        if model_id in self._models:
            self._selected_model = self._models[model_id]
            logger.info(f"Selected model: {self._selected_model.name} ({model_id})")
            return True
        logger.warning(f"Model not found: {model_id}")
        return False

    def get_selected(self) -> Optional[KiloModel]:
        return self._selected_model

    def get_model(self, model_id: str) -> Optional[KiloModel]:
        return self._models.get(model_id)

    async def chat(
        self,
        messages: List[ChatMessage],
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs
    ) -> ChatResponse:
        """Single chat completion (like pressing Enter in IDE chat)."""
        model_id = model or (self._selected_model.id if self._selected_model else "kilo-auto/free")

        payload = {
            "model": model_id,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "stream": stream
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens
        payload.update(kwargs)

        try:
            async with self._session.post(
                f"{self.base_url}/chat/completions",
                json=payload
            ) as resp:
                resp.raise_for_status()
                data = await resp.json()

                choice = data["choices"][0]
                return ChatResponse(
                    content=choice["message"]["content"],
                    model=data.get("model", model_id),
                    usage=data.get("usage", {}),
                    finish_reason=choice.get("finish_reason", "stop")
                )
        except aiohttp.ClientError as e:
            logger.error(f"Chat completion failed: {e}")
            raise

    async def chat_stream(
        self,
        messages: List[ChatMessage],
        model: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """Streaming chat (like token-by-token in IDE)."""
        model_id = model or (self._selected_model.id if self._selected_model else "kilo-auto/free")

        payload = {
            "model": model_id,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature,
            "stream": True
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens

        try:
            async with self._session.post(
                f"{self.base_url}/chat/completions",
                json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.content:
                    line = line.decode("utf-8").strip()
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data)
                            delta = chunk["choices"][0].get("delta", {})
                            if "content" in delta:
                                yield delta["content"]
                        except json.JSONDecodeError:
                            continue
        except aiohttp.ClientError as e:
            logger.error(f"Stream failed: {e}")
            raise

    def quick_chat(
        self,
        prompt: str,
        model: Optional[str] = None,
        system_prompt: str = "You are a helpful coding assistant.",
        **kwargs
    ) -> str:
        """One-shot chat (like IDE quick chat)."""
        messages = [
            ChatMessage(role="system", content=system_prompt),
            ChatMessage(role="user", content=prompt)
        ]
        response = asyncio.run(self.chat(messages, model=model, **kwargs))
        return response.content

    def code_review(
        self,
        code: str,
        model: Optional[str] = None,
        focus: str = "bugs, performance, style"
    ) -> str:
        """Code review with selected model."""
        prompt = f"Review this code for {focus}:\n\n```python\n{code}\n```"
        return self.quick_chat(prompt, model=model, system_prompt="You are an expert code reviewer.")

    def explain_code(
        self,
        code: str,
        model: Optional[str] = None,
        detail: str = "medium"
    ) -> str:
        """Explain code with selected model."""
        prompt = f"Explain this code ({detail} detail):\n\n```python\n{code}\n```"
        return self.quick_chat(prompt, model=model, system_prompt="You are an expert programmer explaining code.")

    def generate_code(
        self,
        spec: str,
        model: Optional[str] = None,
        language: str = "python"
    ) -> str:
        """Generate code from specification."""
        prompt = f"Generate {language} code for: {spec}"
        return self.quick_chat(prompt, model=model, system_prompt=f"You are an expert {language} programmer.")

    def get_fallback_chain(self, primary: str) -> List[str]:
        """Get fallback chain like IDE model fallback."""
        chains = {
            "kilo-auto/free": ["openrouter/free", "nvidia/nemotron-3-ultra:free", "inclusionai/ling-3.0-flash:free"],
            "nvidia/nemotron-3-ultra:free": ["nvidia/nemotron-3-super:free", "inclusionai/ling-3.0-flash:free"],
            "poolside/laguna-s-2.1:free": ["poolside/laguna-xs-2.1:free", "inclusionai/ling-3.0-flash:free"],
        }
        return [primary] + chains.get(primary, ["kilo-auto/free"])

    async def chat_with_fallback(
        self,
        messages: List[ChatMessage],
        primary_model: str,
        **kwargs
    ) -> ChatResponse:
        """Try primary model, fall back through chain on failure."""
        chain = self.get_fallback_chain(primary_model)

        last_error = None
        for model_id in chain:
            if model_id not in self._models:
                continue
            try:
                logger.info(f"Trying model: {model_id}")
                return await self.chat(messages, model=model_id)
            except Exception as e:
                logger.warning(f"Model {model_id} failed: {e}")
                last_error = e
                continue

        raise RuntimeError(f"All models in fallback chain failed: {last_error}")


# Sync wrapper for scripts
class SyncKiloIDE:
    def __init__(self):
        self._ide = None

    def __enter__(self):
        self._ide = KiloIDEInterface()
        return self._ide

    def __exit__(self, *args):
        pass

    def list_models(self, *args, **kwargs) -> List[KiloModel]:
        return self._ide.list_models(*args, **kwargs)

    def select_model(self, model_id: str) -> bool:
        return self._ide.select_model(model_id)

    def get_selected(self) -> Optional[KiloModel]:
        return self._ide.get_selected()

    def get_model(self, model_id: str) -> Optional[KiloModel]:
        return self._ide.get_model(model_id)

    def quick_chat(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
        return self._ide.quick_chat(prompt, model=model, **kwargs)

    def code_review(self, code: str, model: Optional[str] = None, **kwargs) -> str:
        return self._ide.code_review(code, model=model, **kwargs)

    def get_fallback_chain(self, primary: str) -> List[str]:
        return self._ide.get_fallback_chain(primary)


# CLI Demo
async def demo():
    """Demo the IDE-like interface."""
    async with KiloIDEInterface() as ide:
        print("=== Kilo IDE Interface Demo ===\n")

        # 1. List free models (like IDE model picker)
        print("--- Free Models Available ---")
        models = ide.list_models(free_only=True)
        for i, m in enumerate(models):
            print(f"  {i+1}. {m.name} ({m.id})")
            print(f"      Context: {m.context_window:,} | Caps: {', '.join(m.capabilities)}")

        # 2. Select a model (like clicking in picker)
        print("\n--- Selecting Model ---")
        ide.select_model("kilo-auto/free")
        selected = ide.get_selected()
        if selected:
            print(f"Selected: {selected.name} ({selected.id})")
        else:
            print("Failed to select model")

        # 3. Quick chat
        print("\n--- Quick Chat ---")
        response = await ide.quick_chat(
            "Write a Python function to calculate fibonacci recursively with memoization",
            model="kilo-auto/free"
        )
        print(f"Response: {response[:200]}...")

        # 3b. Code review
        print("\n--- Code Review ---")
        code = """
def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)
"""
        review = await ide.code_review(code, focus="performance and bugs")
        print(f"Review: {review[:300]}...")

        # 4. Fallback chain demo
        print("\n--- Fallback Chain ---")
        chain = ide.get_fallback_chain("nvidia/nemotron-3-ultra:free")
        print(f"Fallback chain for Nemotron Ultra: {' -> '.join(chain)}")

        # 5. Model details
        print("\n--- Model Details ---")
        nemo = ide.get_model("nvidia/nemotron-3-ultra:free")
        if nemo:
            print(f"  Name: {nemo.name}")
            print(f"  Context: {nemo.context_window:,} tokens")
            print(f"  Capabilities: {', '.join(nemo.capabilities)}")
            print(f"  Warning: {nemo.description}")


if __name__ == "__main__":
    asyncio.run(demo())