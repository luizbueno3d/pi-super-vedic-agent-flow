"""Multi-Provider LLM Client for Super Vedic Astrology

Provider hierarchy:
1. ChatGPT OAuth (GPT-5.x) — Highest quality when authenticated
2. MiMo 2.5 (Xiaomi) — Primary, generous limits
3. OpenRouter Free Models — Fallback when MiMo is unavailable

5-Call Pipeline:
1. Researcher → Deep chart analysis
2. Critic → Reviews the analysis
3. Gatekeeper → Validates critique quality
4. Verifier → Final OK before generation
5. Generator → Builds the full reading
"""

import os
import asyncio
import time
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))
import httpx
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

# Import ChatGPT OAuth client
try:
    from ..auth.chatgpt_oauth import chatgpt_client, ChatGPTOAuthClient
    CHATGPT_OAUTH_AVAILABLE = True
except ImportError:
    CHATGPT_OAUTH_AVAILABLE = False
    chatgpt_client = None

# Import Vedic Astrology knowledge base
try:
    from ..astrology.knowledge_base import get_planet_dignity, SIGN_RULERS, PLANET_DIGNITIES
    ASTROLOGY_KNOWLEDGE_AVAILABLE = True
except ImportError:
    ASTROLOGY_KNOWLEDGE_AVAILABLE = False
    get_planet_dignity = None
    SIGN_RULERS = {}
    PLANET_DIGNITIES = {}


@dataclass
class LLMResponse:
    content: str
    model: str
    tokens_used: int
    finish_reason: str
    provider: str = ""

    def verify_astrology_facts(self) -> List[str]:
        """Verify astrology facts in the response content."""
        if not ASTROLOGY_KNOWLEDGE_AVAILABLE or not get_planet_dignity:
            return []
        
        errors = []
        content_lower = self.content.lower()
        
        # Check common errors
        checks = [
            # Venus in Capricorn should be friendly, not enemy
            ("venus", "capricorn", "enemy", "Venus in Capricorn is FRIENDLY (Saturn is Venus's friend)"),
            ("venus", "capricorn", "debilitated", "Venus in Capricorn is NOT debilitated"),
            
            # Jupiter debilitation is Capricorn, not Libra
            ("jupiter", "libra", "debilitated", "Jupiter is NOT debilitated in Libra"),
            ("jupiter", "libra", "enemy", "Jupiter in Libra is NOT an enemy sign"),
            
            # Sun rules Leo, not Pisces
            ("sun", "pisces", "own sign", "Sun does NOT rule Pisces (Jupiter rules Pisces)"),
            ("sun", "pisces", "ruling", "Sun does NOT rule Pisces"),
        ]
        
        for planet, sign, error_term, correct_fact in checks:
            if planet in content_lower and sign in content_lower and error_term in content_lower:
                errors.append(f"ERROR: {correct_fact}")
        
        return errors


@dataclass
class ProviderConfig:
    name: str
    base_url: str
    api_key: str
    models: Dict[str, str]  # agent_name -> model_id
    fallback_models: List[str]
    headers: Dict[str, str] = None
    timeout: float = 90.0


class MultiProviderLLMClient:
    """Multi-provider LLM client with ChatGPT OAuth + MiMo + OpenRouter fallback."""

    def __init__(self):
        # ─── ChatGPT OAuth (Highest Priority when authenticated) ────
        self.chatgpt = ProviderConfig(
            name="chatgpt",
            base_url="https://chatgpt.com/backend-api",
            api_key="",  # Will be set when OAuth tokens are available
            models={
                "researcher": "gpt-5.4",
                "critic": "gpt-5.4",
                "gatekeeper": "gpt-5.4-mini",
                "verifier": "gpt-5.4-mini",
                "generator": "gpt-5.4",
            },
            fallback_models=["gpt-5.4", "gpt-5.4-mini", "gpt-5.5"],
            timeout=120.0,
        )
        
        # ─── MiMo 2.5 (Primary) ─────────────────────────────────────
        self.mimo = ProviderConfig(
            name="mimo",
            base_url=os.getenv("MIMO_BASE_URL", "https://token-plan-sgp.xiaomimimo.com/v1"),
            api_key=os.getenv("MIMO_API_KEY", ""),
            models={
                "researcher": "mimo-v2.5",
                "critic": "mimo-v2.5",
                "gatekeeper": "mimo-v2.5",
                "verifier": "mimo-v2.5",
                "generator": "mimo-v2.5",
            },
            fallback_models=["mimo-v2.5", "mimo-v2.5-pro"],
        )

        # ─── OpenRouter Free Models (Fallback) ───────────────────────
        self.openrouter = ProviderConfig(
            name="openrouter",
            base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
            api_key=os.getenv("OPENROUTER_API_KEY", ""),
            models={
                "researcher": "nvidia/nemotron-3-super-120b-a12b:free",
                "critic": "nvidia/nemotron-3-super-120b-a12b:free",
                "gatekeeper": "google/gemma-4-31b-it:free",
                "verifier": "google/gemma-4-31b-it:free",
                "generator": "nvidia/nemotron-3-super-120b-a12b:free",
            },
            fallback_models=[
                "nvidia/nemotron-3-super-120b-a12b:free",
                "google/gemma-4-31b-it:free",
            ],
            headers={
                "HTTP-Referer": "https://super-vedic-astrology.com",
                "X-Title": "Super Vedic Astrology",
            },
        )

        # Provider priority order
        self.providers = [self.chatgpt, self.mimo, self.openrouter]

        # Rate limit tracking
        self._last_call_time: Dict[str, float] = {}
        self._min_interval = 2.0  # seconds between calls to same provider

    def _get_default_headers(self, provider: ProviderConfig) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if provider.api_key:
            headers["Authorization"] = f"Bearer {provider.api_key}"
        if provider.headers:
            headers.update(provider.headers)
        return headers

    async def _call_provider(
        self,
        provider: ProviderConfig,
        messages: list[Dict[str, str]],
        model: str,
        temperature: float,
        max_tokens: int,
    ) -> LLMResponse:
        """Make a single API call to a provider with retry on rate limits."""
        headers = self._get_default_headers(provider)
        last_error = None

        for attempt in range(3):
            try:
                payload = {
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                }

                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{provider.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                        timeout=provider.timeout,
                    )

                    # Handle rate limits with backoff
                    if response.status_code == 429:
                        wait = (attempt + 1) * 15
                        print(f"[LLM:{provider.name}] Rate limited on {model}, waiting {wait}s ({attempt+1}/3)")
                        await asyncio.sleep(wait)
                        continue

                    response.raise_for_status()
                    data = response.json()

                    # Handle reasoning models (MiMo) - extract content
                    choice = data["choices"][0]
                    msg = choice["message"]

                    # Some models put main content in 'content', reasoning in 'reasoning_content'
                    content = msg.get("content", "")
                    if not content and msg.get("reasoning_content"):
                        # For reasoning-only responses, use reasoning as content
                        content = msg["reasoning_content"]

                    tokens_used = data.get("usage", {}).get("total_tokens", 0)

                    print(f"[LLM:{provider.name}] ✓ {model} — {tokens_used} tokens")

                    return LLMResponse(
                        content=content,
                        model=data.get("model", model),
                        tokens_used=tokens_used,
                        finish_reason=choice.get("finish_reason", "stop"),
                        provider=provider.name,
                    )

            except Exception as e:
                last_error = e
                if "429" in str(e):
                    wait = (attempt + 1) * 15
                    print(f"[LLM:{provider.name}] Rate limited on {model}, waiting {wait}s")
                    await asyncio.sleep(wait)
                    continue
                print(f"[LLM:{provider.name}] Error on {model}: {e}")
                break  # Non-rate-limit error, move to next provider

        raise last_error or Exception(f"Provider {provider.name} failed")

    async def chat_completion(
        self,
        messages: list[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> LLMResponse:
        """
        Send a chat completion request.
        Tries providers in order: ChatGPT OAuth → MiMo → OpenRouter.
        For each provider, tries the specified model, then provider's fallbacks.
        """
        errors = []

        # Special handling for ChatGPT OAuth provider
        if CHATGPT_OAUTH_AVAILABLE and chatgpt_client and chatgpt_client.state.is_authenticated:
            try:
                # Convert messages format for ChatGPT API
                chatgpt_messages = []
                for msg in messages:
                    chatgpt_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
                
                content = await chatgpt_client.get_model_response(
                    messages=chatgpt_messages,
                    model=model or "gpt-5.4",
                    temperature=temperature,
                    max_tokens=max_tokens,
                    reasoning_effort="medium"
                )
                
                return LLMResponse(
                    content=content,
                    model=model or "gpt-5.4",
                    tokens_used=0,  # Token counting not available in this mode
                    finish_reason="stop",
                    provider="chatgpt",
                )
            except Exception as e:
                errors.append(f"chatgpt/{model or 'gpt-5.4'}: {e}")
                print(f"[LLM:chatgpt] OAuth call failed, falling back to other providers: {e}")
        
        # Standard provider fallback chain
        for provider in self.providers:
            # Skip ChatGPT provider in standard flow (handled above)
            if provider.name == "chatgpt":
                continue
                
            if not provider.api_key:
                continue

            # Build model list: requested model first, then provider fallbacks
            models_to_try = []
            if model:
                # Check if requested model belongs to this provider
                if any(model in v for v in provider.models.values()) or model in provider.fallback_models:
                    models_to_try.append(model)
            else:
                # Use first provider's fallback as default
                models_to_try.extend(provider.fallback_models[:1])

            # Add remaining fallbacks
            for m in provider.fallback_models:
                if m not in models_to_try:
                    models_to_try.append(m)

            for try_model in models_to_try:
                try:
                    result = await self._call_provider(
                        provider, messages, try_model, temperature, max_tokens
                    )
                    return result
                except Exception as e:
                    errors.append(f"{provider.name}/{try_model}: {e}")
                    continue

        raise Exception(f"All providers failed:\n" + "\n".join(errors))

    def get_model_for_agent(self, agent_name: str) -> str:
        """Get the primary model for an agent from the first available provider."""
        if CHATGPT_OAUTH_AVAILABLE and chatgpt_client and chatgpt_client.state.is_authenticated:
            if agent_name in self.chatgpt.models:
                return self.chatgpt.models[agent_name]

        for provider in self.providers:
            if provider.name == "chatgpt":
                continue
            if provider.api_key and agent_name in provider.models:
                return provider.models[agent_name]
        return "mimo-v2.5"  # Default fallback


# Singleton instance
llm_client = MultiProviderLLMClient()
