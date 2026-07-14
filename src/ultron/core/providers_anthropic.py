"""
Anthropic Provider — Best Code Reasoning Fallback
"""

import os
from typing import List, Optional
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage
from langchain_core.language_models import BaseChatModel

from .providers import (
    LLMProvider, ProviderType, ModelSpec, ModelCapability,
    ProviderConfig, provider_registry
)


class AnthropicProvider(LLMProvider):
    ANTHROPIC_MODELS = [
        ModelSpec(
            provider=ProviderType.ANTHROPIC,
            model_id="claude-3-5-sonnet-20241022",
            display_name="Claude 3.5 Sonnet",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE,
                ModelCapability.LONG_CONTEXT
            ],
            context_window=200000,
            max_output_tokens=8192,
            cost_per_1k_input=0.003,
            cost_per_1k_output=0.015,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=True,
            api_key_env="ANTHROPIC_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.ANTHROPIC,
            model_id="claude-3-5-haiku-20241022",
            display_name="Claude 3.5 Haiku",
            capabilities=[
                ModelCapability.FAST, ModelCapability.CHEAP,
                ModelCapability.CODE, ModelCapability.TOOL_USE
            ],
            context_window=200000,
            max_output_tokens=8192,
            cost_per_1k_input=0.0008,
            cost_per_1k_output=0.004,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=True,
            api_key_env="ANTHROPIC_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.ANTHROPIC,
            model_id="claude-3-opus-20240229",
            display_name="Claude 3 Opus",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE,
                ModelCapability.LONG_CONTEXT
            ],
            context_window=200000,
            max_output_tokens=4096,
            cost_per_1k_input=0.015,
            cost_per_1k_output=0.075,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=True,
            api_key_env="ANTHROPIC_API_KEY",
        ),
    ]
    
    def __init__(self, config: Optional[ProviderConfig] = None):
        self.config = config or ProviderConfig(
            provider=ProviderType.ANTHROPIC,
            api_key=os.getenv("ANTHROPIC_API_KEY"),
        )
    
    @property
    def provider_type(self) -> ProviderType:
        return ProviderType.ANTHROPIC
    
    @property
    def available_models(self) -> List[ModelSpec]:
        return self.ANTHROPIC_MODELS
    
    def create_chat_model(self, model_spec: ModelSpec, **kwargs) -> BaseChatModel:
        return ChatAnthropic(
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
                headers = {"x-api-key": self.config.api_key, "anthropic-version": "2023-06-01"}
                resp = await client.get("https://api.anthropic.com/v1/models", headers=headers)
                return resp.status_code == 200
        except Exception:
            return False
    
    def estimate_tokens(self, messages: List[BaseMessage], model: str) -> int:
        total_chars = sum(len(m.content) for m in messages if hasattr(m, 'content'))
        return total_chars // 4


_anthropic_provider = AnthropicProvider()
provider_registry.register(_anthropic_provider)