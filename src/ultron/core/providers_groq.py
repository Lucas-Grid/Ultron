"""
Groq Provider — Fast Inference Fallback
"""

import os
from typing import List, Optional
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage
from langchain_core.language_models import BaseChatModel

from .providers import (
    LLMProvider, ProviderType, ModelSpec, ModelCapability,
    ProviderConfig, provider_registry
)


class GroqProvider(LLMProvider):
    GROQ_MODELS = [
        ModelSpec(
            provider=ProviderType.GROQ,
            model_id="llama-3.1-70b-versatile",
            display_name="Llama 3.1 70B (Groq)",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.FAST, ModelCapability.TOOL_USE
            ],
            context_window=131072,
            max_output_tokens=8192,
            cost_per_1k_input=0.00059,
            cost_per_1k_output=0.00079,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=True,
            api_key_env="GROQ_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.GROQ,
            model_id="llama-3.1-8b-instant",
            display_name="Llama 3.1 8B Instant (Groq)",
            capabilities=[
                ModelCapability.FAST, ModelCapability.CHEAP,
                ModelCapability.TOOL_USE
            ],
            context_window=131072,
            max_output_tokens=8192,
            cost_per_1k_input=0.00005,
            cost_per_1k_output=0.00008,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=True,
            api_key_env="GROQ_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.GROQ,
            model_id="mixtral-8x7b-32768",
            display_name="Mixtral 8x7B (Groq)",
            capabilities=[
                ModelCapability.REASONING, ModelCapability.FAST,
                ModelCapability.TOOL_USE
            ],
            context_window=32768,
            max_output_tokens=8192,
            cost_per_1k_input=0.00027,
            cost_per_1k_output=0.00027,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=True,
            api_key_env="GROQ_API_KEY",
        ),
    ]
    
    def __init__(self, config: Optional[ProviderConfig] = None):
        self.config = config or ProviderConfig(
            provider=ProviderType.GROQ,
            api_key=os.getenv("GROQ_API_KEY"),
        )
    
    @property
    def provider_type(self) -> ProviderType:
        return ProviderType.GROQ
    
    @property
    def available_models(self) -> List[ModelSpec]:
        return self.GROQ_MODELS
    
    def create_chat_model(self, model_spec: ModelSpec, **kwargs) -> BaseChatModel:
        return ChatGroq(
            model=model_spec.model_id,
            api_key=kwargs.get("api_key") or self.config.api_key,
            temperature=kwargs.get("temperature", 0.0),
            max_tokens=kwargs.get("max_tokens", model_spec.max_output_tokens),
            timeout=self.config.timeout,
            max_retries=self.config.max_retries,
        )
    
    async def health_check(self) -> bool:
        try:
            import httpx
            async with httpx.AsyncClient(timeout=10.0) as client:
                headers = {"Authorization": f"Bearer {self.config.api_key}"}
                resp = await client.get("https://api.groq.com/openai/v1/models", headers=headers)
                return resp.status_code == 200
        except Exception:
            return False
    
    def estimate_tokens(self, messages: List[BaseMessage], model: str) -> int:
        total_chars = sum(len(m.content) for m in messages if hasattr(m, 'content'))
        return total_chars // 4


_groq_provider = GroqProvider()
provider_registry.register(_groq_provider)