"""
OpenAI Provider — Fallback
"""

import os
from typing import List, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage
from langchain_core.language_models import BaseChatModel

from .providers import (
    LLMProvider, ProviderType, ModelSpec, ModelCapability,
    ProviderConfig, provider_registry
)


class OpenAIProvider(LLMProvider):
    OPENAI_MODELS = [
        ModelSpec(
            provider=ProviderType.OPENAI,
            model_id="gpt-4o",
            display_name="GPT-4o",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE,
                ModelCapability.LONG_CONTEXT, ModelCapability.VISION
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.005,
            cost_per_1k_output=0.015,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=True,
            api_key_env="OPENAI_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.OPENAI,
            model_id="gpt-4o-mini",
            display_name="GPT-4o Mini",
            capabilities=[
                ModelCapability.FAST, ModelCapability.CHEAP,
                ModelCapability.CODE, ModelCapability.TOOL_USE,
                ModelCapability.VISION
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.00015,
            cost_per_1k_output=0.0006,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=True,
            api_key_env="OPENAI_API_KEY",
        ),
    ]
    
    def __init__(self, config: Optional[ProviderConfig] = None):
        self.config = config or ProviderConfig(
            provider=ProviderType.OPENAI,
            api_key=os.getenv("OPENAI_API_KEY"),
        )
    
    @property
    def provider_type(self) -> ProviderType:
        return ProviderType.OPENAI
    
    @property
    def available_models(self) -> List[ModelSpec]:
        return self.OPENAI_MODELS
    
    def create_chat_model(self, model_spec: ModelSpec, **kwargs) -> BaseChatModel:
        return ChatOpenAI(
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
                resp = await client.get("https://api.openai.com/v1/models", headers=headers)
                return resp.status_code == 200
        except Exception:
            return False
    
    def estimate_tokens(self, messages: List[BaseMessage], model: str) -> int:
        total_chars = sum(len(m.content) for m in messages if hasattr(m, 'content'))
        return total_chars // 4


_openai_provider = OpenAIProvider()
provider_registry.register(_openai_provider)