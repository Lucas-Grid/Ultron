"""
Ollama Provider — LOCAL MODELS (Free, Private)
Auto-discovers pulled models
"""

import os
from typing import List, Optional
from langchain_ollama import ChatOllama
from langchain_core.messages import BaseMessage
from langchain_core.language_models import BaseChatModel

from .providers import (
    LLMProvider, ProviderType, ModelSpec, ModelCapability,
    ProviderConfig, provider_registry
)


class OllamaProvider(LLMProvider):
    """Local Ollama provider — auto-discovers pulled models"""
    
    # Known good models for coding — capabilities inferred from model name
    KNOWN_MODELS = {
        "codellama:70b": ModelCapability.CODE,
        "codellama:34b": ModelCapability.CODE,
        "codellama:13b": ModelCapability.CODE,
        "codellama:7b": ModelCapability.CODE,
        "llama3.1:405b": ModelCapability.REASONING,
        "llama3.1:70b": ModelCapability.REASONING,
        "llama3.1:8b": ModelCapability.FAST,
        "nemotron3:8b": ModelCapability.REASONING,
        "qwen2.5:72b": ModelCapability.CODE,
        "qwen2.5:32b": ModelCapability.CODE,
        "qwen2.5:14b": ModelCapability.CODE,
        "deepseek-coder:33b": ModelCapability.CODE,
        "deepseek-coder:6.7b": ModelCapability.CODE,
        "mistral:7b": ModelCapability.FAST,
        "mixtral:8x7b": ModelCapability.REASONING,
        "phi3:14b": ModelCapability.FAST,
        "phi3:3.8b": ModelCapability.CHEAP,
    }
    
    def __init__(self, config: Optional[ProviderConfig] = None):
        self.config = config or ProviderConfig(
            provider=ProviderType.OLLAMA,
            api_base=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        )
        self._cached_models: Optional[List[ModelSpec]] = None
    
    @property
    def provider_type(self) -> ProviderType:
        return ProviderType.OLLAMA
    
    @property
    def available_models(self) -> List[ModelSpec]:
        if self._cached_models is None:
            self._cached_models = self._discover_models()
        return self._cached_models
    
    def _discover_models(self) -> List[ModelSpec]:
        """Query Ollama for locally available models"""
        import httpx
        models = []
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.get(f"{self.config.api_base}/api/tags")
                if resp.status_code == 200:
                    for m in resp.json().get("models", []):
                        name = m["name"]
                        capabilities = [ModelCapability.CHEAP, ModelCapability.FAST]  # Local = free
                        for known, cap in self.KNOWN_MODELS.items():
                            if known in name.lower():
                                capabilities = [cap, ModelCapability.CHEAP, ModelCapability.FAST]
                                break
                        models.append(ModelSpec(
                            provider=ProviderType.OLLAMA,
                            model_id=name,
                            display_name=name,
                            capabilities=capabilities,
                            context_window=8192,  # Default, varies by model
                            max_output_tokens=4096,
                            cost_per_1k_input=0.0,
                            cost_per_1k_output=0.0,
                            supports_streaming=True,
                            supports_structured_output=False,
                            supports_tools="tool" in name.lower() or "coder" in name.lower(),
                            api_base=self.config.api_base,
                        ))
        except Exception:
            pass
        return models
    
    def refresh_models(self):
        """Force refresh model list"""
        self._cached_models = None
        _ = self.available_models
    
    def create_chat_model(self, model_spec: ModelSpec, **kwargs) -> BaseChatModel:
        return ChatOllama(
            model=model_spec.model_id,
            base_url=kwargs.get("api_base") or self.config.api_base,
            temperature=kwargs.get("temperature", 0.0),
            num_predict=kwargs.get("max_tokens", model_spec.max_output_tokens),
        )
    
    async def health_check(self) -> bool:
        try:
            import httpx
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.config.api_base}/api/tags")
                return resp.status_code == 200
        except Exception:
            return False
    
    def estimate_tokens(self, messages: List[BaseMessage], model: str) -> int:
        total_chars = sum(len(m.content) for m in messages if hasattr(m, 'content'))
        return total_chars // 4


_ollama_provider = OllamaProvider()
provider_registry.register(_ollama_provider)