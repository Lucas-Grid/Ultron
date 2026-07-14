"""
Provider Abstraction Layer — NVIDIA NIM Primary, Multi-Provider Fallback
All providers implement this interface. No Anthropic/OpenAI hardcoding anywhere.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, AsyncIterator, Dict, List, Optional, Union
from pydantic import BaseModel, Field
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_core.outputs import ChatResult


class ProviderType(str, Enum):
    """Supported provider types — NIM is PRIMARY"""
    NVIDIA_NIM = "nvidia_nim"
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GROQ = "groq"
    GOOGLE_GENAI = "google_genai"
    OLLAMA = "ollama"
    CUSTOM = "custom"


class ModelCapability(str, Enum):
    """Model capability tags for routing"""
    CODE = "code"
    REASONING = "reasoning"
    FAST = "fast"
    CHEAP = "cheap"
    LONG_CONTEXT = "long_context"
    STRUCTURED_OUTPUT = "structured_output"
    TOOL_USE = "tool_use"
    VISION = "vision"


class ModelSpec(BaseModel):
    """Complete model specification"""
    provider: ProviderType
    model_id: str
    display_name: str
    capabilities: List[ModelCapability] = Field(default_factory=list)
    context_window: int = 4096
    max_output_tokens: int = 2048
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0
    supports_streaming: bool = True
    supports_structured_output: bool = False
    supports_tools: bool = False
    api_base: Optional[str] = None
    api_key_env: Optional[str] = None
    extra_params: Dict[str, Any] = Field(default_factory=dict)


class ProviderConfig(BaseModel):
    """Provider-level configuration"""
    provider: ProviderType
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    organization: Optional[str] = None
    timeout: float = 60.0
    max_retries: int = 3
    default_headers: Dict[str, str] = Field(default_factory=dict)
    rate_limit_rpm: Optional[int] = None
    rate_limit_tpm: Optional[int] = None


class LLMProvider(ABC):
    """Abstract base for all LLM providers"""
    
    @property
    @abstractmethod
    def provider_type(self) -> ProviderType:
        """Provider identifier"""
        pass
    
    @property
    @abstractmethod
    def available_models(self) -> List[ModelSpec]:
        """List of available models with capabilities"""
        pass
    
    @abstractmethod
    def create_chat_model(
        self,
        model_spec: ModelSpec,
        **kwargs
    ) -> BaseChatModel:
        """Create a LangChain-compatible chat model"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Verify provider connectivity"""
        pass
    
    @abstractmethod
    def estimate_tokens(self, messages: List[BaseMessage], model: str) -> int:
        """Estimate token count for a conversation"""
        pass


class ProviderRegistry:
    """Central registry for all providers — NIM registered first"""
    
    def __init__(self):
        self._providers: Dict[ProviderType, LLMProvider] = {}
        self._model_cache: Dict[str, ModelSpec] = {}
    
    def register(self, provider: LLMProvider) -> None:
        self._providers[provider.provider_type] = provider
        for model in provider.available_models:
            self._model_cache[f"{provider.provider_type.value}:{model.model_id}"] = model
    
    def get_provider(self, provider_type: ProviderType) -> Optional[LLMProvider]:
        return self._providers.get(provider_type)
    
    def get_model(self, model_key: str) -> Optional[ModelSpec]:
        return self._model_cache.get(model_key)
    
    def list_all_models(self) -> List[ModelSpec]:
        return list(self._model_cache.values())
    
    def list_models_by_capability(self, capability: ModelCapability) -> List[ModelSpec]:
        return [m for m in self._model_cache.values() if capability in m.capabilities]


# Global registry instance
provider_registry = ProviderRegistry()