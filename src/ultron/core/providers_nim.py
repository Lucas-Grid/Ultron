"""
NVIDIA NIM Provider — PRIMARY PROVIDER
Supports: Nemotron 3 Ultra, Nemotron 4, Llama 3.1, Mixtral, CodeLlama, etc.
"""

import os
from typing import Any, Dict, List, Optional
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.messages import BaseMessage
from langchain_core.language_models import BaseChatModel

from .providers import (
    LLMProvider, ProviderType, ModelSpec, ModelCapability,
    ProviderConfig, provider_registry
)


class NVIDIANIMProvider(LLMProvider):
    """NVIDIA NIM provider with full model catalog"""
    
    # NIM Model Catalog — verified against NVIDIA NIM API (2025-07)
    NIM_MODELS = [
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="nvidia/nemotron-3-ultra-550b-a55b",
            display_name="Nemotron 3 Ultra 550B",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE,
                ModelCapability.LONG_CONTEXT
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=False,  # NIM library doesn't support bind_tools
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="nvidia/nemotron-4-340b-instruct",
            display_name="Nemotron 4 340B Instruct",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE,
                ModelCapability.LONG_CONTEXT
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=False,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="meta/llama-3.3-70b-instruct",
            display_name="Llama 3.3 70B Instruct",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.FAST, ModelCapability.TOOL_USE,
                ModelCapability.LONG_CONTEXT
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=False,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="meta/llama-3.1-70b-instruct",
            display_name="Llama 3.1 70B Instruct",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.FAST, ModelCapability.TOOL_USE
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=False,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="deepseek-ai/deepseek-v4-pro",
            display_name="DeepSeek v4 Pro",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.TOOL_USE, ModelCapability.LONG_CONTEXT
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=False,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="qwen/qwen3.5-397b-a17b",
            display_name="Qwen 3.5 397B",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.TOOL_USE, ModelCapability.LONG_CONTEXT
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=False,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="nvidia/nemotron-mini-4b-instruct",
            display_name="Nemotron Mini 4B (Fast/Cheap)",
            capabilities=[
                ModelCapability.FAST, ModelCapability.CHEAP,
            ],
            context_window=4096,
            max_output_tokens=2048,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=False,
            api_key_env="NVIDIA_API_KEY",
        ),
    ]
    
    def __init__(self, config: Optional[ProviderConfig] = None):
        self.config = config or ProviderConfig(
            provider=ProviderType.NVIDIA_NIM,
            api_key=os.getenv("NVIDIA_API_KEY"),
            api_base=os.getenv("NVIDIA_API_BASE", "https://integrate.api.nvidia.com/v1"),
        )
    
    @property
    def provider_type(self) -> ProviderType:
        return ProviderType.NVIDIA_NIM
    
    @property
    def available_models(self) -> List[ModelSpec]:
        return self.NIM_MODELS
    
    def create_chat_model(self, model_spec: ModelSpec, **kwargs) -> BaseChatModel:
        """Create ChatNVIDIA instance with model-specific config"""
        # Fall back to live env var at call time (config may have been
        # loaded after provider registration at import time)
        api_key = (
            kwargs.get("api_key")
            or self.config.api_key
            or (os.getenv(model_spec.api_key_env) if model_spec.api_key_env else None)
            or os.getenv("NVIDIA_API_KEY")
        )
        api_base = (
            kwargs.get("api_base")
            or self.config.api_base
            or os.getenv("NVIDIA_API_BASE", "https://integrate.api.nvidia.com/v1")
        )
        
        return ChatNVIDIA(
            model=model_spec.model_id,
            api_key=api_key,
            base_url=api_base,
            temperature=kwargs.get("temperature", 0.0),
            max_tokens=kwargs.get("max_tokens", model_spec.max_output_tokens),
            top_p=kwargs.get("top_p", 1.0),
            streaming=kwargs.get("streaming", False),
            timeout=kwargs.get("timeout", self.config.timeout),
            max_retries=self.config.max_retries,
        )
    
    async def health_check(self) -> bool:
        """Test NIM connectivity"""
        try:
            import httpx
            api_key = self.config.api_key or os.getenv("NVIDIA_API_KEY")
            async with httpx.AsyncClient(timeout=10.0) as client:
                headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
                resp = await client.get(f"{self.config.api_base}/models", headers=headers)
                return resp.status_code == 200
        except Exception:
            return False
    
    def estimate_tokens(self, messages: List[BaseMessage], model: str) -> int:
        """Rough token estimation — NIM uses standard tokenization"""
        total_chars = sum(len(m.content) for m in messages if hasattr(m, 'content'))
        return total_chars // 4  # Approximate


# Auto-register on import
_nim_provider = NVIDIANIMProvider()
provider_registry.register(_nim_provider)