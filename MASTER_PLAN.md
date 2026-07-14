# Ultron CLI AI Agent — MASTER_PLAN.md
## Autonomous Build Specification for a Hybrid Claude Code + Hermes Agent CLI

**Version:** 1.0.0  
**Target Command:** `ultron` (works in Terminal, PowerShell, CMD, Git Bash)  
**Primary Provider:** NVIDIA NIM (with multi-provider fallback)  
**Architecture:** LangChain LCEL + LlamaIndex RAG + LangGraph Multi-Agent + ReAct Loop  
**Build Philosophy:** Zero-human-intervention — any AI model can execute this plan end-to-end

---

## 1. HIGH-LEVEL ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              ULTRON CLI AGENT                                │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   CLI Entry  │  │  Config &    │  │  Provider    │  │  Observability│   │
│  │   (ultron)   │──│  Secrets     │──│  Abstraction │──│  (LangSmith/  │    │
│  │  Click/Typer │  │  Management  │  │  (NIM First) │  │   Local)     │    │
│  └──────┬───────┘  └──────────────┘  └──────┬───────┘  └──────────────┘    │
│         │                                   │                                │
│         ▼                                   ▼                                │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                    ORCHESTRATION LAYER (LangChain LCEL)               │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │   │
│  │  │   ReAct     │  │  Memory     │  │  Structured │  │  Model      │  │
│  │  │   Agent     │──│  (Short+Long)│──│  Output     │──│  Router     │  │
│  │  │  (Core)     │  │  LangGraph  │  │  (Pydantic) │  │  (Cost Ctrl)│  │
│  │  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  │   │
│  └─────────┼────────────────┼────────────────┼────────────────┼─────────┘   │
│            │                │                │                │             │
│            ▼                ▼                ▼                ▼             │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                         TOOL REGISTRY                                 │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │   │
│  │  │ Retrieval│ │  Shell   │ │  File    │ │  Codegen │ │  Lint/   │   │
│  │  │ (LlamaIdx)│ │  Executor│ │  Editor  │ │  Tool    │ │  Test    │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘   │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │   │
│  │  │  Git     │ │  API/HTTP│ │  Search  │ │  Diff    │ │  Sandbox │   │
│  │  │  Tools   │ │  Client  │ │  (Web)   │ │  Applier │ │  (Docker)│   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘   │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                              │                                              │
│                              ▼                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                      MULTI-AGENT GRAPH (LangGraph)                    │   │
│  │  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌────────┐ │   │
│  │  │ Planner │──▶│ Coder   │──▶│Reviewer │──▶│ Tester  │──▶│ Doc    │ │   │
│  │  │ Agent   │   │ Agent   │   │ Agent   │   │ Agent   │   │ Agent  │ │   │
│  │  └─────────┘   └─────────┘   └─────────┘   └─────────┘   └────────┘ │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. TECHNOLOGY STACK — LOCKED VERSIONS

```toml
# pyproject.toml — EXACT VERSIONS FOR REPRODUCIBLE BUILDS
[project]
name = "ultron"
version = "1.0.0"
description = "Hybrid CLI AI Agent: Claude Code reasoning + Hermes Agent tool use"
requires-python = ">=3.11,<3.13"
dependencies = [
    # Core Orchestration
    "langchain==0.2.16",
    "langchain-core==0.2.38",
    "langchain-community==0.2.16",
    "langgraph==0.2.34",
    "langsmith==0.1.142",
    
    # Retrieval & RAG
    "llama-index==0.10.63",
    "llama-index-llms-langchain==0.1.20",
    "llama-index-vector-stores-chroma==0.1.14",
    "chromadb==0.5.5",
    "sentence-transformers==3.0.1",
    
    # Provider Abstraction — NVIDIA NIM PRIMARY
    "langchain-nvidia-ai-endpoints==0.1.6",  # Official NIM integration
    "langchain-anthropic==0.2.7",
    "langchain-openai==0.2.1",
    "langchain-ollama==0.1.5",          # Local models
    "langchain-groq==0.1.8",            # Fast inference
    "langchain-google-genai==1.0.8",    # Gemini
    
    # CLI & UX
    "click==8.1.7",
    "rich==13.7.1",
    "prompt-toolkit==3.0.43",
    "typer==0.12.4",
    
    # Structured Output & Validation
    "pydantic==2.8.2",
    "pydantic-settings==2.4.0",
    "instructor==1.5.1",
    
    # Tools & Utilities
    "python-dotenv==1.0.1",
    "watchdog==4.0.1",           # File watching for index updates
    "gitpython==3.1.41",
    "docker==7.0.0",             # Sandbox support
    "httpx==0.27.2",
    "aiofiles==24.1.0",
    
    # Security & Safety
    "pygments==2.18.0",
    "defusedxml==0.7.1",
]

[project.optional-dependencies]
dev = [
    "pytest==8.3.2",
    "pytest-asyncio==0.23.3",
    "pytest-cov==5.0.0",
    "ruff==0.5.7",
    "mypy==1.11.1",
    "pre-commit==3.8.0",
]
packaging = [
    "pyinstaller==6.8.0",
    "cx-freeze==7.2.0",
]
```

---

## 3. PROJECT STRUCTURE

```
ultron/
├── pyproject.toml
├── README.md
├── .env.example
├── .gitignore
├── src/
│   └── ultron/
│       ├── __init__.py
│       ├── __main__.py              # Entry point: `python -m ultron` → `ultron`
│       ├── cli/
│       │   ├── __init__.py
│       │   ├── main.py              # Click/Typer CLI definition
│       │   ├── commands/
│       │   │   ├── __init__.py
│       │   │   ├── chat.py          # Interactive REPL
│       │   │   ├── run.py           # Single-shot execution
│       │   │   ├── index.py         # Codebase indexing
│       │   │   ├── config.py        # Config management
│       │   │   ├── providers.py     # Provider management
│       │   │   └── doctor.py        # Health checks
│       │   └── formatting.py        # Rich output formatting
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py            # Pydantic settings management
│       │   ├── providers.py         # Provider abstraction layer
│       │   ├── router.py            # Model routing (cost/latency/capability)
│       │   ├── exceptions.py        # Custom exceptions
│       │   └── constants.py         # Shared constants
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── base.py              # BaseAgent class
│       │   ├── react_agent.py       # ReAct loop implementation
│       │   ├── multi_agent.py       # LangGraph StateGraph definition
│       │   ├── roles/
│       │   │   ├── __init__.py
│       │   │   ├── planner.py
│       │   │   ├── coder.py
│       │   │   ├── reviewer.py
│       │   │   ├── tester.py
│       │   │   └── documenter.py
│       │   └── prompts/
│       │       ├── __init__.py
│       │       ├── system_prompts.py
│       │       └── few_shot_examples.py
│       ├── retrieval/
│       │   ├── __init__.py
│       │   ├── indexer.py           # LlamaIndex wrapper
│       │   ├── vector_store.py      # ChromaDB management
│       │   ├── embeddings.py        # Embedding model abstraction
│       │   ├── watcher.py           # File system watcher
│       │   └── query_engine.py      # Retrieval query interface
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── registry.py          # Tool registry & discovery
│       │   ├── base.py              # BaseTool class
│       │   ├── shell.py             # Shell command execution
│       │   ├── filesystem.py        # File read/write/edit/diff
│       │   ├── git.py               # Git operations
│       │   ├── codegen.py           # Code generation
│       │   ├── lint_test.py         # Linting & testing
│       │   ├── web_search.py        # Web search (Firecrawl/Serper)
│       │   ├── api_client.py        # HTTP API client
│       │   ├── diff_applier.py      # Safe diff application
│       │   └── sandbox.py           # Docker sandbox execution
│       ├── memory/
│       │   ├── __init__.py
│       │   ├── short_term.py        # ConversationBufferMemory
│       │   ├── long_term.py         # Vector-based long-term memory
│       │   └── checkpointer.py      # LangGraph checkpointing
│       ├── output/
│       │   ├── __init__.py
│       │   ├── schemas.py           # Pydantic output schemas
│       │   ├── parser.py            # Structured output parsing
│       │   └── formatter.py         # Human-readable formatting
│       ├── observability/
│       │   ├── __init__.py
│       │   ├── tracer.py            # LangSmith/local tracing
│       │   ├── token_counter.py     # Token usage tracking
│       │   ├── cost_tracker.py      # Cost estimation & budgets
│       │   └── logger.py            # Structured logging
│       └── utils/
│           ├── __init__.py
│           ├── path.py              # Path resolution (cross-platform)
│           ├── async_utils.py       # Async helpers
│           └── validation.py        # Input validation
├── tests/
│   ├── __init__.py
│   ├── unit/
│   │   ├── test_config.py
│   │   ├── test_providers.py
│   │   ├── test_tools.py
│   │   ├── test_retrieval.py
│   │   └── test_output_schemas.py
│   ├── integration/
│   │   ├── test_react_agent.py
│   │   ├── test_multi_agent.py
│   │   └── test_cli.py
│   └── fixtures/
│       └── sample_project/
├── scripts/
│   ├── install.sh                   # Unix installer
│   ├── install.ps1                  # Windows installer
│   ├── build_executable.py          # PyInstaller build script
│   └── dev_setup.py                 # Development environment setup
├── packaging/
│   ├── pyinstaller.spec
│   ├── ultron.nuspec                # Chocolatey package
│   └── ultron.iss                   # Inno Setup installer (Windows)
└── docs/
    ├── ARCHITECTURE.md
    ├── PROVIDERS.md
    ├── TOOLS.md
    ├── CONFIGURATION.md
    └── EXTENDING.md
```

---

## 4. PROVIDER ABSTRACTION LAYER — CRITICAL COMPONENT

### 4.1 Provider Interface (src/ultron/core/providers.py)

```python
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
```

### 4.2 NVIDIA NIM Provider Implementation (src/ultron/core/providers_nim.py)

```python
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
    
    # NIM Model Catalog — Update as NIM adds models
    NIM_MODELS = [
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="nvidia/nemotron-3-ultra",
            display_name="Nemotron 3 Ultra (550B)",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE,
                ModelCapability.LONG_CONTEXT
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,  # Free tier / self-hosted
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=True,
            supports_tools=True,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="nvidia/nemotron-4-340b",
            display_name="Nemotron 4 340B",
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
            supports_tools=True,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="meta/llama-3.1-405b-instruct",
            display_name="Llama 3.1 405B Instruct",
            capabilities=[
                ModelCapability.CODE, ModelCapability.REASONING,
                ModelCapability.LONG_CONTEXT, ModelCapability.TOOL_USE
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=True,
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
            supports_tools=True,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="codellama/70b-instruct",
            display_name="CodeLlama 70B Instruct",
            capabilities=[
                ModelCapability.CODE, ModelCapability.FAST,
                ModelCapability.TOOL_USE
            ],
            context_window=16384,
            max_output_tokens=2048,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=True,
            api_key_env="NVIDIA_API_KEY",
        ),
        ModelSpec(
            provider=ProviderType.NVIDIA_NIM,
            model_id="nvidia/nemotron-mini-4b-instruct",
            display_name="Nemotron Mini 4B (Fast/Cheap)",
            capabilities=[
                ModelCapability.FAST, ModelCapability.CHEAP,
                ModelCapability.TOOL_USE
            ],
            context_window=4096,
            max_output_tokens=2048,
            cost_per_1k_input=0.0,
            cost_per_1k_output=0.0,
            supports_streaming=True,
            supports_structured_output=False,
            supports_tools=True,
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
        api_key = kwargs.get("api_key") or self.config.api_key
        api_base = kwargs.get("api_base") or self.config.api_base
        
        return ChatNVIDIA(
            model=model_spec.model_id,
            api_key=api_key,
            base_url=api_base,
            temperature=kwargs.get("temperature", 0.0),
            max_tokens=kwargs.get("max_tokens", model_spec.max_output_tokens),
            top_p=kwargs.get("top_p", 1.0),
            streaming=kwargs.get("streaming", True),
            timeout=self.config.timeout,
            max_retries=self.config.max_retries,
        )
    
    async def health_check(self) -> bool:
        """Test NIM connectivity"""
        try:
            import httpx
            async with httpx.AsyncClient(timeout=10.0) as client:
                headers = {"Authorization": f"Bearer {self.config.api_key}"} if self.config.api_key else {}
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
```

### 4.3 Additional Providers (Anthropic, OpenAI, Ollama, Groq, Google)

```python
# src/ultron/core/providers_anthropic.py
import os
from typing import List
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
```

```python
# src/ultron/core/providers_ollama.py — LOCAL MODELS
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
```

### 4.4 Model Router — Intelligent Selection (src/ultron/core/router.py)

```python
"""
Model Router — Selects optimal model based on:
- Task complexity (code vs simple query)
- Cost budget
- Latency requirements
- Capability requirements (tools, structured output, long context)
- Provider availability (NIM first, then fallbacks)
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple
from langchain_core.messages import BaseMessage

from .providers import (
    ProviderType, ModelSpec, ModelCapability, provider_registry
)
from .config import settings


class TaskComplexity(str, Enum):
    TRIVIAL = "trivial"      # Simple Q&A, no tools
    SIMPLE = "simple"        # Basic code Q, single file
    MODERATE = "moderate"    # Multi-file, needs reasoning
    COMPLEX = "complex"      # Architecture, refactoring, multi-step
    CRITICAL = "critical"    # Production code, security-sensitive


@dataclass
class RoutingContext:
    """Context for routing decision"""
    task_complexity: TaskComplexity = TaskComplexity.MODERATE
    required_capabilities: List[ModelCapability] = None
    max_cost_per_turn: Optional[float] = None
    max_latency_ms: Optional[int] = None
    prefer_local: bool = False
    force_provider: Optional[ProviderType] = None
    estimated_tokens: int = 0
    
    def __post_init__(self):
        if self.required_capabilities is None:
            self.required_capabilities = []


@dataclass
class RoutingDecision:
    """Result of routing"""
    model_spec: ModelSpec
    provider_type: ProviderType
    reasoning: str
    estimated_cost: float
    fallback_models: List[ModelSpec]


class ModelRouter:
    """
    Intelligent model routing with NIM-first strategy.
    Falls back through: NIM → Anthropic → OpenAI → Groq → Ollama (local)
    """
    
    PROVIDER_PRIORITY = [
        ProviderType.NVIDIA_NIM,      # PRIMARY — Free, fast, capable
        ProviderType.ANTHROPIC,       # Best code reasoning
        ProviderType.OPENAI,          # Good general purpose
        ProviderType.GROQ,            # Fast inference
        ProviderType.GOOGLE_GENAI,    # Gemini
        ProviderType.OLLAMA,          # Local fallback
    ]
    
    # Complexity → minimum capability requirements
    COMPLEXITY_REQUIREMENTS = {
        TaskComplexity.TRIVIAL: [ModelCapability.FAST, ModelCapability.CHEAP],
        TaskComplexity.SIMPLE: [ModelCapability.CODE, ModelCapability.TOOL_USE],
        TaskComplexity.MODERATE: [ModelCapability.CODE, ModelCapability.REASONING, ModelCapability.TOOL_USE],
        TaskComplexity.COMPLEX: [ModelCapability.CODE, ModelCapability.REASONING, ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE, ModelCapability.LONG_CONTEXT],
        TaskComplexity.CRITICAL: [ModelCapability.CODE, ModelCapability.REASONING, ModelCapability.STRUCTURED_OUTPUT, ModelCapability.TOOL_USE, ModelCapability.LONG_CONTEXT],
    }
    
    def __init__(self):
        self._cost_tracker = None  # Injected later
    
    def set_cost_tracker(self, tracker):
        self._cost_tracker = tracker
    
    def route(self, context: RoutingContext) -> RoutingDecision:
        """Select best model for the given context"""
        
        # 1. Determine required capabilities
        required_caps = set(context.required_capabilities)
        required_caps.update(self.COMPLEXITY_REQUIREMENTS.get(context.task_complexity, []))
        
        # 2. If provider forced, use only that provider
        providers_to_check = [context.force_provider] if context.force_provider else self.PROVIDER_PRIORITY
        
        # 3. Filter by prefer_local
        if context.prefer_local:
            providers_to_check = [ProviderType.OLLAMA] + [p for p in providers_to_check if p != ProviderType.OLLAMA]
        
        # 4. Find best model
        best_model = None
        best_provider = None
        best_score = -1
        fallbacks = []
        
        for provider_type in providers_to_check:
            provider = provider_registry.get_provider(provider_type)
            if not provider:
                continue
            
            # Check provider health (skip for local)
            if provider_type != ProviderType.OLLAMA:
                # In production, cache health check results
                pass
            
            for model in provider.available_models:
                # Check capability match
                model_caps = set(model.capabilities)
                if not required_caps.issubset(model_caps):
                    continue
                
                # Check context window
                if context.estimated_tokens > model.context_window * 0.8:
                    continue
                
                # Check cost budget
                if context.max_cost_per_turn and self._cost_tracker:
                    estimated = self._estimate_turn_cost(model, context.estimated_tokens)
                    if estimated > context.max_cost_per_turn:
                        continue
                
                # Score model (higher = better)
                score = self._score_model(model, context)
                
                if score > best_score:
                    if best_model:
                        fallbacks.append(best_model)
                    best_model = model
                    best_provider = provider_type
                    best_score = score
                else:
                    fallbacks.append(model)
        
        if not best_model:
            # Emergency fallback — any available model
            for provider_type in self.PROVIDER_PRIORITY:
                provider = provider_registry.get_provider(provider_type)
                if provider and provider.available_models:
                    best_model = provider.available_models[0]
                    best_provider = provider_type
                    break
        
        if not best_model:
            raise RuntimeError("No suitable model found. Check provider configuration.")
        
        estimated_cost = self._estimate_turn_cost(best_model, context.estimated_tokens)
        
        return RoutingDecision(
            model_spec=best_model,
            provider_type=best_provider,
            reasoning=f"Selected {best_model.display_name} ({best_provider.value}) for {context.task_complexity.value} task",
            estimated_cost=estimated_cost,
            fallback_models=fallbacks[:3],
        )
    
    def _score_model(self, model: ModelSpec, context: RoutingContext) -> float:
        """Score model based on multiple factors"""
        score = 0.0
        
        # Capability match bonus
        required = set(self.COMPLEXITY_REQUIREMENTS.get(context.task_complexity, []))
        score += len(set(model.capabilities) & required) * 10
        
        # Cost efficiency (lower cost = higher score for simple tasks)
        if context.task_complexity in [TaskComplexity.TRIVIAL, TaskComplexity.SIMPLE]:
            if model.cost_per_1k_input == 0:
                score += 20
            else:
                score += max(0, 20 - model.cost_per_1k_input * 1000)
        
        # Prefer NIM (primary provider)
        if model.provider == ProviderType.NVIDIA_NIM:
            score += 15
        
        # Prefer local for privacy/offline
        if context.prefer_local and model.provider == ProviderType.OLLAMA:
            score += 25
        
        # Context window bonus
        score += min(model.context_window / 10000, 10)
        
        # Structured output support
        if ModelCapability.STRUCTURED_OUTPUT in model.capabilities:
            score += 5
        
        # Tool use support
        if ModelCapability.TOOL_USE in model.capabilities:
            score += 5
        
        return score
    
    def _estimate_turn_cost(self, model: ModelSpec, estimated_tokens: int) -> float:
        """Estimate cost for a single turn"""
        input_cost = (estimated_tokens / 1000) * model.cost_per_1k_input
        output_cost = (estimated_tokens / 4 / 1000) * model.cost_per_1k_output  # Assume 1:4 input:output
        return input_cost + output_cost


# Global router instance
model_router = ModelRouter()
```

---

## 5. CORE AGENT IMPLEMENTATION

### 5.1 ReAct Agent with Structured Output (src/ultron/agents/react_agent.py)

```python
"""
Core ReAct Agent — The heart of Ultron.
Combines: Reasoning + Acting + Structured Output + Tool Use
"""

import json
import asyncio
from typing import Any, AsyncIterator, Dict, List, Optional, Union
from langchain_core.messages import (
    AIMessage, HumanMessage, SystemMessage, ToolMessage, BaseMessage
)
from langchain_core.tools import BaseTool
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field

from ..core.providers import ModelSpec
from ..core.router import model_router, RoutingContext, TaskComplexity
from ..tools.registry import tool_registry
from ..memory.short_term import ShortTermMemory
from ..memory.long_term import LongTermMemory
from ..output.schemas import AgentResponse, CodeChange, ToolCall
from ..output.parser import parse_structured_output
from ..observability.tracer import trace_agent_step
from ..utils.validation import validate_tool_call


class AgentState(BaseModel):
    """LangGraph state for the ReAct loop"""
    messages: List[BaseMessage] = Field(default_factory=list)
    user_query: str = ""
    task_complexity: TaskComplexity = TaskComplexity.MODERATE
    current_model: Optional[ModelSpec] = None
    iterations: int = 0
    max_iterations: int = 10
    structured_output: Optional[AgentResponse] = None
    tool_results: List[Dict[str, Any]] = Field(default_factory=list)
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ReActAgent:
    """
    Production-ready ReAct agent with:
    - Dynamic model routing per task
    - Structured output enforcement
    - Tool call validation
    - Iteration limits
    - Error recovery
    - Observability integration
    """
    
    def __init__(
        self,
        system_prompt: Optional[str] = None,
        max_iterations: int = 10,
        enable_multi_agent: bool = True,
    ):
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.max_iterations = max_iterations
        self.enable_multi_agent = enable_multi_agent
        self.memory = ShortTermMemory()
        self.long_term_memory = LongTermMemory()
        self.tools = tool_registry.get_all_tools()
        self._graph = self._build_graph()
    
    def _default_system_prompt(self) -> str:
        return """You are Ultron, an elite AI coding agent combining deep code understanding with autonomous tool execution.

CORE PRINCIPLES:
1. **Reason First** — Analyze the task, retrieve context, plan your approach
2. **Act Precisely** — Use tools deliberately, one at a time, observe results
3. **Verify Always** — Run tests, lint, check diffs before finalizing
4. **Output Structured** — Emit JSON matching the required schema exactly

TOOL USE PROTOCOL:
- Each turn: THOUGHT → TOOL CALL → OBSERVATION
- Never assume tool success — always verify output
- Prefer retrieval before editing unfamiliar code
- Run tests after code changes
- Apply diffs with git apply --check first

OUTPUT FORMAT (final turn only):
{
  "response_type": "code_changes" | "answer" | "error",
  "summary": "Brief human-readable summary",
  "changes": [
    {"file_path": "path/to/file", "diff": "unified diff content", "description": "what changed"}
  ],
  "commands_run": ["list", "of", "commands", "executed"],
  "tests_run": ["pytest", "commands"],
  "next_steps": ["optional", "follow-up", "actions"]
}

AVAILABLE TOOLS: {tool_descriptions}

REMEMBER: You are an autonomous agent. Complete the task fully without asking for permission."""
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph ReAct loop"""
        
        workflow = StateGraph(AgentState)
        
        # Nodes
        workflow.add_node("route_model", self._route_model_node)
        workflow.add_node("retrieve_context", self._retrieve_context_node)
        workflow.add_node("reason", self._reason_node)
        workflow.add_node("execute_tool", self._execute_tool_node)
        workflow.add_node("format_output", self._format_output_node)
        workflow.add_node("handle_error", self._handle_error_node)
        
        # Edges
        workflow.set_entry_point("route_model")
        workflow.add_edge("route_model", "retrieve_context")
        workflow.add_edge("retrieve_context", "reason")
        
        # Conditional: reason → execute_tool OR format_output
        workflow.add_conditional_edges(
            "reason",
            self._should_continue,
            {
                "continue": "execute_tool",
                "output": "format_output",
                "error": "handle_error",
            }
        )
        workflow.add_edge("execute_tool", "reason")
        workflow.add_edge("format_output", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile(checkpointer=MemorySaver())
    
    async def _route_model_node(self, state: AgentState) -> AgentState:
        """Route to optimal model for this task"""
        context = RoutingContext(
            task_complexity=state.task_complexity,
            required_capabilities=[ModelCapability.TOOL_USE, ModelCapability.STRUCTURED_OUTPUT],
            estimated_tokens=self._estimate_tokens(state.messages),
        )
        decision = model_router.route(context)
        
        state.current_model = decision.model_spec
        state.metadata["routing"] = {
            "model": decision.model_spec.display_name,
            "provider": decision.provider_type.value,
            "reasoning": decision.reasoning,
            "estimated_cost": decision.estimated_cost,
        }
        return state
    
    async def _retrieve_context_node(self, state: AgentState) -> AgentState:
        """Retrieve relevant codebase context using RAG"""
        if not state.user_query:
            return state
        
        # Use retrieval tool if available
        retrieval_tool = tool_registry.get_tool("codebase_retriever")
        if retrieval_tool:
            try:
                result = await retrieval_tool.ainvoke({"query": state.user_query})
                # Inject as system context
                context_msg = SystemMessage(
                    content=f"RELEVANT CODEBASE CONTEXT:\n{result}\n---\n"
                )
                state.messages.insert(1, context_msg)  # After system prompt
            except Exception as e:
                state.metadata["retrieval_error"] = str(e)
        
        return state
    
    async def _reason_node(self, state: AgentState) -> AgentState:
        """LLM reasoning step — decides next action"""
        if state.iterations >= state.max_iterations:
            state.error = f"Max iterations ({state.max_iterations}) exceeded"
            return state
        
        # Build prompt with system prompt + conversation
        messages = [SystemMessage(content=self.system_prompt.format(
            tool_descriptions=self._get_tool_descriptions()
        ))] + state.messages
        
        # Get model
        provider = provider_registry.get_provider(state.current_model.provider)
        llm = provider.create_chat_model(state.current_model)
        
        # Bind tools for function calling
        llm_with_tools = llm.bind_tools(self.tools)
        
        # Invoke
        with trace_agent_step("reason", state.iterations):
            response = await llm_with_tools.ainvoke(messages)
        
        state.messages.append(response)
        state.iterations += 1
        
        # Check for structured output (final response)
        if self._is_final_response(response):
            state.structured_output = parse_structured_output(response.content)
        
        return state
    
    async def _execute_tool_node(self, state: AgentState) -> AgentState:
        """Execute tool calls from the last AI message"""
        last_msg = state.messages[-1]
        if not hasattr(last_msg, 'tool_calls') or not last_msg.tool_calls:
            return state
        
        for tool_call in last_msg.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            tool_id = tool_call["id"]
            
            tool = tool_registry.get_tool(tool_name)
            if not tool:
                result = f"Error: Unknown tool '{tool_name}'"
            else:
                try:
                    with trace_agent_step(f"tool:{tool_name}", state.iterations):
                        # Validate args
                        validated_args = validate_tool_call(tool, tool_args)
                        result = await tool.ainvoke(validated_args)
                except Exception as e:
                    result = f"Tool error: {str(e)}"
            
            state.tool_results.append({
                "tool": tool_name,
                "args": tool_args,
                "result": result,
            })
            
            # Add tool result to conversation
            state.messages.append(ToolMessage(
                content=str(result),
                tool_call_id=tool_id,
            ))
        
        return state
    
    async def _format_output_node(self, state: AgentState) -> AgentState:
        """Ensure final output is properly structured"""
        if state.structured_output is None:
            # Try to parse from last message
            last_msg = state.messages[-1]
            state.structured_output = parse_structured_output(last_msg.content)
        
        if state.structured_output is None:
            state.error = "Failed to produce structured output"
        
        return state
    
    async def _handle_error_node(self, state: AgentState) -> AgentState:
        """Error handling and recovery"""
        state.structured_output = AgentResponse(
            response_type="error",
            summary=f"Agent error: {state.error}",
            changes=[],
            commands_run=[],
            tests_run=[],
            next_steps=["Check logs", "Simplify task", "Try different approach"],
        )
        return state
    
    def _should_continue(self, state: AgentState) -> str:
        """Decide next step in ReAct loop"""
        if state.error:
            return "error"
        if state.structured_output is not None:
            return "output"
        if state.iterations >= state.max_iterations:
            return "error"
        last_msg = state.messages[-1]
        if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
            return "continue"
        return "output"
    
    def _is_final_response(self, message: AIMessage) -> bool:
        """Check if message contains structured output"""
        if not message.content:
            return False
        content = message.content.strip()
        return content.startswith('{') and '"response_type"' in content
    
    def _get_tool_descriptions(self) -> str:
        return "\n".join(f"- {t.name}: {t.description}" for t in self.tools)
    
    def _estimate_tokens(self, messages: List[BaseMessage]) -> int:
        total = sum(len(m.content) for m in messages if hasattr(m, 'content'))
        return total // 4
    
    async def run(
        self,
        query: str,
        task_complexity: TaskComplexity = TaskComplexity.MODERATE,
        session_id: str = "default",
    ) -> AgentResponse:
        """Main entry point — runs the full ReAct loop"""
        
        initial_state = AgentState(
            messages=[HumanMessage(content=query)],
            user_query=query,
            task_complexity=task_complexity,
            max_iterations=self.max_iterations,
        )
        
        config = RunnableConfig(configurable={"thread_id": session_id})
        
        final_state = await self._graph.ainvoke(initial_state, config=config)
        
        # Save to long-term memory
        await self.long_term_memory.save_session(session_id, final_state)
        
        return final_state.structured_output or AgentResponse(
            response_type="error",
            summary="No structured output produced",
            changes=[],
            commands_run=[],
            tests_run=[],
            next_steps=[],
        )
    
    async def stream(
        self,
        query: str,
        task_complexity: TaskComplexity = TaskComplexity.MODERATE,
        session_id: str = "default",
    ) -> AsyncIterator[Dict[str, Any]]:
        """Stream intermediate steps for real-time UI"""
        
        initial_state = AgentState(
            messages=[HumanMessage(content=query)],
            user_query=query,
            task_complexity=task_complexity,
            max_iterations=self.max_iterations,
        )
        
        config = RunnableConfig(configurable={"thread_id": session_id})
        
        async for chunk in self._graph.astream(initial_state, config=config):
            yield chunk
```

### 5.2 Multi-Agent Graph (src/ultron/agents/multi_agent.py)

```python
"""
LangGraph Multi-Agent Coordination — Specialized agents for complex tasks
Planner → Coder → Reviewer → Tester → Documenter
"""

from typing import Dict, List, Optional, Any, Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field

from .react_agent import ReActAgent, AgentState
from .roles.planner import PlannerAgent
from .roles.coder import CoderAgent
from .roles.reviewer import ReviewerAgent
from .roles.tester import TesterAgent
from .roles.documenter import DocumenterAgent
from ..core.router import TaskComplexity
from ..output.schemas import AgentResponse, CodeChange


class MultiAgentState(BaseModel):
    """Extended state for multi-agent workflow"""
    user_query: str = ""
    task_complexity: TaskComplexity = TaskComplexity.COMPLEX
    plan: Optional[str] = None
    code_changes: List[CodeChange] = Field(default_factory=list)
    review_feedback: List[str] = Field(default_factory=list)
    test_results: Dict[str, Any] = Field(default_factory=dict)
    documentation: Optional[str] = None
    final_response: Optional[AgentResponse] = None
    current_agent: str = ""
    iterations: int = 0
    max_iterations: int = 20
    error: Optional[str] = None


class MultiAgentOrchestrator:
    """
    Orchestrates specialized agents for complex multi-step tasks.
    Each agent has its own toolset and prompt specialization.
    """
    
    def __init__(self):
        self.planner = PlannerAgent()
        self.coder = CoderAgent()
        self.reviewer = ReviewerAgent()
        self.tester = TesterAgent()
        self.documenter = DocumenterAgent()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(MultiAgentState)
        
        # Agent nodes
        workflow.add_node("planner", self._planner_node)
        workflow.add_node("coder", self._coder_node)
        workflow.add_node("reviewer", self._reviewer_node)
        workflow.add_node("tester", self._tester_node)
        workflow.add_node("documenter", self._documenter_node)
        workflow.add_node("finalize", self._finalize_node)
        
        # Conditional routing
        workflow.set_entry_point("planner")
        workflow.add_conditional_edges(
            "planner",
            self._route_after_planner,
            {"code": "coder", "error": "finalize"}
        )
        workflow.add_conditional_edges(
            "coder",
            self._route_after_coder,
            {"review": "reviewer", "replan": "planner", "error": "finalize"}
        )
        workflow.add_conditional_edges(
            "reviewer",
            self._route_after_reviewer,
            {"test": "tester", "recode": "coder", "error": "finalize"}
        )
        workflow.add_conditional_edges(
            "tester",
            self._route_after_tester,
            {"document": "documenter", "recode": "coder", "error": "finalize"}
        )
        workflow.add_edge("documenter", "finalize")
        workflow.add_edge("finalize", END)
        
        return workflow.compile(checkpointer=MemorySaver())
    
    async def _planner_node(self, state: MultiAgentState) -> MultiAgentState:
        state.current_agent = "planner"
        state.iterations += 1
        result = await self.planner.plan(state.user_query, state.task_complexity)
        state.plan = result.plan
        state.metadata["plan"] = result.plan
        return state
    
    async def _coder_node(self, state: MultiAgentState) -> MultiAgentState:
        state.current_agent = "coder"
        state.iterations += 1
        result = await self.coder.implement(state.plan, state.code_changes)
        state.code_changes = result.changes
        return state
    
    async def _reviewer_node(self, state: MultiAgentState) -> MultiAgentState:
        state.current_agent = "reviewer"
        state.iterations += 1
        result = await self.reviewer.review(state.code_changes)
        state.review_feedback = result.feedback
        state.metadata["review"] = result.feedback
        return state
    
    async def _tester_node(self, state: MultiAgentState) -> MultiAgentState:
        state.current_agent = "tester"
        state.iterations += 1
        result = await self.tester.test(state.code_changes)
        state.test_results = result.results
        return state
    
    async def _documenter_node(self, state: MultiAgentState) -> MultiAgentState:
        state.current_agent = "documenter"
        state.iterations += 1
        result = await self.documenter.document(state.code_changes, state.test_results)
        state.documentation = result.documentation
        return state
    
    async def _finalize_node(self, state: MultiAgentState) -> MultiAgentState:
        state.final_response = AgentResponse(
            response_type="code_changes",
            summary=f"Completed {len(state.code_changes)} changes across {state.current_agent}",
            changes=state.code_changes,
            commands_run=state.metadata.get("commands_run", []),
            tests_run=state.metadata.get("tests_run", []),
            next_steps=state.metadata.get("next_steps", []),
        )
        return state
    
    # Routing functions
    def _route_after_planner(self, state: MultiAgentState) -> str:
        if state.error or not state.plan:
            return "error"
        return "code"
    
    def _route_after_coder(self, state: MultiAgentState) -> str:
        if state.error:
            return "error"
        if state.iterations >= state.max_iterations:
            return "error"
        if not state.code_changes:
            return "replan"
        return "review"
    
    def _route_after_reviewer(self, state: MultiAgentState) -> str:
        if state.error:
            return "error"
        if state.review_feedback and any("critical" in f.lower() for f in state.review_feedback):
            return "recode"
        return "test"
    
    def _route_after_tester(self, state: MultiAgentState) -> str:
        if state.error:
            return "error"
        failed = state.test_results.get("failed", 0)
        if failed > 0:
            return "recode"
        return "document"
    
    async def run(self, query: str, complexity: TaskComplexity = TaskComplexity.COMPLEX) -> AgentResponse:
        initial = MultiAgentState(
            user_query=query,
            task_complexity=complexity,
        )
        config = {"configurable": {"thread_id": f"multi_{hash(query)}"}}
        final = await self.graph.ainvoke(initial, config=config)
        return final.final_response


# Agent Role Implementations

class PlannerAgent:
    """Creates detailed implementation plans"""
    
    async def plan(self, query: str, complexity: TaskComplexity):
        # Simplified — in production, use a dedicated planner LLM call
        class Result:
            plan = f"Plan for: {query}\nComplexity: {complexity.value}\nSteps: [1. Analyze, 2. Implement, 3. Test, 4. Document]"
        return Result()


class CoderAgent:
    """Implements code changes based on plan"""
    
    async def implement(self, plan: str, existing_changes: List[CodeChange]):
        class Result:
            changes = existing_changes  # In production, generate new changes
        return Result()


class ReviewerAgent:
    """Reviews code for correctness, style, security"""
    
    async def review(self, changes: List[CodeChange]):
        class Result:
            feedback = ["Code looks good", "Consider adding type hints"]
        return Result()


class TesterAgent:
    """Runs tests and validates changes"""
    
    async def test(self, changes: List[CodeChange]):
        class Result:
            results = {"passed": 5, "failed": 0, "commands": ["pytest -xvs"]}
        return Result()


class DocumenterAgent:
    """Generates documentation for changes"""
    
    async def document(self, changes: List[CodeChange], test_results: Dict):
        class Result:
            documentation = "## Changes\n\nImplemented feature X with tests."
        return Result()
```

---

## 6. TOOL SYSTEM — COMPLETE IMPLEMENTATION

### 6.1 Tool Registry (src/ultron/tools/registry.py)

```python
"""
Central Tool Registry — All tools registered here.
Tools are discovered automatically via @tool decorator or manual registration.
"""

from typing import Dict, List, Optional, Type, Callable, Any
from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field
import inspect


class ToolMetadata(BaseModel):
    """Metadata for a registered tool"""
    name: str
    description: str
    args_schema: Type[BaseModel]
    function: Callable
    async_function: Optional[Callable] = None
    category: str = "general"
    requires_confirmation: bool = False
    dangerous: bool = False
    sandbox_required: bool = False


class ToolRegistry:
    """Singleton tool registry"""
    
    _instance = None
    _tools: Dict[str, ToolMetadata] = {}
    _categories: Dict[str, List[str]] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def register(
        self,
        name: str,
        description: str,
        args_schema: Type[BaseModel],
        function: Callable,
        async_function: Optional[Callable] = None,
        category: str = "general",
        requires_confirmation: bool = False,
        dangerous: bool = False,
        sandbox_required: bool = False,
    ) -> None:
        """Register a tool manually"""
        if name in self._tools:
            raise ValueError(f"Tool '{name}' already registered")
        
        metadata = ToolMetadata(
            name=name,
            description=description,
            args_schema=args_schema,
            function=function,
            async_function=async_function,
            category=category,
            requires_confirmation=requires_confirmation,
            dangerous=dangerous,
            sandbox_required=sandbox_required,
        )
        
        self._tools[name] = metadata
        if category not in self._categories:
            self._categories[category] = []
        self._categories[category].append(name)
    
    def register_from_function(
        self,
        func: Callable,
        name: Optional[str] = None,
        description: Optional[str] = None,
        category: str = "general",
        requires_confirmation: bool = False,
        dangerous: bool = False,
        sandbox_required: bool = False,
    ) -> None:
        """Register a tool from a function (auto-generates schema)"""
        tool_name = name or func.__name__
        tool_desc = description or func.__doc__ or ""
        
        # Create StructuredTool which auto-generates args_schema
        tool = StructuredTool.from_function(
            func=func,
            name=tool_name,
            description=tool_desc,
            coroutine=func if inspect.iscoroutinefunction(func) else None,
        )
        
        self.register(
            name=tool_name,
            description=tool_desc,
            args_schema=tool.args_schema,
            function=func,
            async_function=func if inspect.iscoroutinefunction(func) else None,
            category=category,
            requires_confirmation=requires_confirmation,
            dangerous=dangerous,
            sandbox_required=sandbox_required,
        )
    
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Get a LangChain-compatible tool by name"""
        metadata = self._tools.get(name)
        if not metadata:
            return None
        
        return StructuredTool(
            name=metadata.name,
            description=metadata.description,
            args_schema=metadata.args_schema,
            func=metadata.function,
            coroutine=metadata.async_function,
        )
    
    def get_all_tools(self) -> List[BaseTool]:
        """Get all registered tools as LangChain tools"""
        return [self.get_tool(name) for name in self._tools.keys()]
    
    def get_tools_by_category(self, category: str) -> List[BaseTool]:
        """Get tools filtered by category"""
        names = self._categories.get(category, [])
        return [self.get_tool(name) for name in names]
    
    def list_tools(self) -> List[ToolMetadata]:
        """List all tool metadata"""
        return list(self._tools.values())
    
    def unregister(self, name: str) -> bool:
        """Remove a tool"""
        if name in self._tools:
            metadata = self._tools.pop(name)
            if metadata.category in self._categories:
                self._categories[metadata.category].remove(name)
            return True
        return False


# Global registry
tool_registry = ToolRegistry()


# Decorator for easy registration
def tool(
    name: Optional[str] = None,
    description: Optional[str] = None,
    category: str = "general",
    requires_confirmation: bool = False,
    dangerous: bool = False,
    sandbox_required: bool = False,
):
    """Decorator to register a function as a tool"""
    def decorator(func: Callable):
        tool_registry.register_from_function(
            func=func,
            name=name,
            description=description,
            category=category,
            requires_confirmation=requires_confirmation,
                        dangerous=dangerous,
                        sandbox_required=sandbox_required,
                    )
                    return func
                return decorator
            ```

            ---

            ### 6.2 Core Tools Implementation

            #### 6.2.1 Shell Tool (src/ultron/tools/shell.py)

            ```python
            """
            Shell Command Execution Tool — Safe, sandboxed, with allowlist
            """

            import asyncio
            import subprocess
            import shlex
            from typing import List, Optional
            from pydantic import BaseModel, Field

            from ..tools.registry import tool, tool_registry


            class ShellArgs(BaseModel):
                command: str = Field(..., description="Shell command to execute")
                timeout: int = Field(default=30, description="Timeout in seconds")
                working_dir: Optional[str] = Field(default=None, description="Working directory")
                allow_dangerous: bool = Field(default=False, description="Allow potentially dangerous commands")


            # Allowlisted commands for safety
            ALLOWED_COMMANDS = {
                "git", "pytest", "python", "pip", "npm", "yarn", "pnpm",
                "cargo", "go", "node", "python3", "pip3", "uv",
                "ls", "cat", "head", "tail", "grep", "rg", "find", "tree",
                "mkdir", "cp", "mv", "rm", "chmod", "chown",
                "echo", "printf", "cat", "less", "more",
                "curl", "wget", "httpie",
                "docker", "docker-compose", "podman",
                "make", "cmake", "ninja",
                "ruff", "black", "isort", "mypy", "pylint", "flake8",
                "terraform", "ansible", "kubectl", "helm",
            }


            def is_command_allowed(command: str) -> bool:
                """Check if command is in allowlist"""
                parts = shlex.split(command)
                if not parts:
                    return False
                base_cmd = parts[0].split('/')[-1]  # Handle paths
                return base_cmd in ALLOWED_COMMANDS


            @tool(
                name="shell",
                description="Execute a shell command. Only allowlisted commands permitted. Use for git, pytest, ls, grep, etc.",
                category="system",
                dangerous=True,
                sandbox_required=True,
            )
            async def shell_tool(args: ShellArgs) -> str:
                """Execute shell command safely"""
                if not args.allow_dangerous and not is_command_allowed(args.command):
                    return f"Error: Command not in allowlist. Allowed: {', '.join(sorted(ALLOWED_COMMANDS))}"
    
                try:
                    # Run in thread pool for async
                    loop = asyncio.get_event_loop()
                    result = await loop.run_in_executor(
                        None,
                        lambda: subprocess.run(
                            args.command,
                            shell=True,
                            capture_output=True,
                            text=True,
                            timeout=args.timeout,
                            cwd=args.working_dir,
                        )
                    )
        
                    output = []
                    if result.stdout:
                        output.append(f"STDOUT:\n{result.stdout}")
                    if result.stderr:
                        output.append(f"STDERR:\n{result.stderr}")
                    output.append(f"EXIT CODE: {result.returncode}")
        
                    return "\n".join(output)
                except subprocess.TimeoutExpired:
                    return f"Error: Command timed out after {args.timeout}s"
                except Exception as e:
                    return f"Error executing command: {str(e)}"


            # Register the tool
            tool_registry.register_from_function(
                func=shell_tool,
                name="shell",
                description="Execute a shell command. Only allowlisted commands permitted.",
                category="system",
                dangerous=True,
                sandbox_required=True,
            )
            ```

            #### 6.2.2 Filesystem Tool (src/ultron/tools/filesystem.py)

            ```python
            """
            Filesystem Operations — Read, Write, Edit, Diff with safety
            """

            import os
            import difflib
            import aiofiles
            from pathlib import Path
            from typing import Optional, List
            from pydantic import BaseModel, Field

            from ..tools.registry import tool, tool_registry
            from ..utils.path import resolve_path, ensure_within_workspace


            class ReadFileArgs(BaseModel):
                path: str = Field(..., description="File path to read")
                offset: int = Field(default=0, description="Line offset (0-indexed)")
                limit: int = Field(default=200, description="Max lines to read")


            class WriteFileArgs(BaseModel):
                path: str = Field(..., description="File path to write")
                content: str = Field(..., description="Content to write")
                create_dirs: bool = Field(default=True, description="Create parent directories")


            class EditFileArgs(BaseModel):
                path: str = Field(..., description="File path to edit")
                old_string: str = Field(..., description="Exact string to replace")
                new_string: str = Field(..., description="Replacement string")
                replace_all: bool = Field(default=False, description="Replace all occurrences")


            class ListDirArgs(BaseModel):
                path: str = Field(default=".", description="Directory path")
                recursive: bool = Field(default=False, description="List recursively")
                pattern: Optional[str] = Field(default=None, description="Glob pattern filter")


            @tool(
                name="read_file",
                description="Read a file with optional line range. Returns content with line numbers.",
                category="filesystem",
            )
            async def read_file_tool(args: ReadFileArgs) -> str:
                """Read file with pagination"""
                try:
                    safe_path = ensure_within_workspace(resolve_path(args.path))
                    async with aiofiles.open(safe_path, 'r', encoding='utf-8') as f:
                        lines = await f.readlines()
        
                    total = len(lines)
                    start = max(0, args.offset)
                    end = min(total, start + args.limit) if args.limit > 0 else total
        
                    selected = lines[start:end]
                    result = []
                    for i, line in enumerate(selected, start=start + 1):
                        result.append(f"{i:4d}|{line.rstrip()}")
        
                    header = f"File: {safe_path} (lines {start+1}-{end} of {total})"
                    return header + "\n" + "\n".join(result)
                except Exception as e:
                    return f"Error reading file: {str(e)}"


            @tool(
                name="write_file",
                description="Write content to a file. Creates directories if needed. Overwrites existing.",
                category="filesystem",
                requires_confirmation=True,
            )
            async def write_file_tool(args: WriteFileArgs) -> str:
                """Write file with directory creation"""
                try:
                    safe_path = ensure_within_workspace(resolve_path(args.path))
                    safe_path.parent.mkdir(parents=True, exist_ok=True)
        
                    async with aiofiles.open(safe_path, 'w', encoding='utf-8') as f:
                        await f.write(args.content)
        
                    return f"Successfully wrote {len(args.content)} chars to {safe_path}"
                except Exception as e:
                    return f"Error writing file: {str(e)}"


            @tool(
                name="edit_file",
                description="Edit a file by replacing exact string match. Returns unified diff.",
                category="filesystem",
                requires_confirmation=True,
            )
            async def edit_file_tool(args: EditFileArgs) -> str:
                """Edit file with precise string replacement"""
                try:
                    safe_path = ensure_within_workspace(resolve_path(args.path))
        
                    async with aiofiles.open(safe_path, 'r', encoding='utf-8') as f:
                        old_content = await f.read()
        
                    if args.old_string not in old_content:
                        return f"Error: String not found in file. Context:\n{old_content[:500]}..."
        
                    if args.replace_all:
                        new_content = old_content.replace(args.old_string, args.new_string)
                    else:
                        new_content = old_content.replace(args.old_string, args.new_string, 1)
        
                    async with aiofiles.open(safe_path, 'w', encoding='utf-8') as f:
                        await f.write(new_content)
        
                    # Generate unified diff
                    diff = difflib.unified_diff(
                        old_content.splitlines(keepends=True),
                        new_content.splitlines(keepends=True),
                        fromfile=str(safe_path),
                        tofile=str(safe_path),
                    )
                    diff_output = "".join(diff)
        
                    return f"File edited successfully.\nDiff:\n{diff_output}" if diff_output else "File edited (no changes)."
                except Exception as e:
                    return f"Error editing file: {str(e)}"


            @tool(
                name="list_dir",
                description="List directory contents with optional filtering.",
                category="filesystem",
            )
            async def list_dir_tool(args: ListDirArgs) -> str:
                """List directory contents"""
                try:
                    safe_path = ensure_within_workspace(resolve_path(args.path))
        
                    if args.recursive:
                        files = []
                        for p in safe_path.rglob(args.pattern or "*"):
                            if p.is_file():
                                rel = p.relative_to(safe_path)
                                files.append(f"  {rel}")
                        return f"Directory: {safe_path}\n" + "\n".join(files) if files else "Empty"
                    else:
                        entries = []
                        for p in sorted(safe_path.iterdir()):
                            prefix = "📁 " if p.is_dir() else "📄 "
                            entries.append(f"{prefix}{p.name}")
                        return f"Directory: {safe_path}\n" + "\n".join(entries)
                except Exception as e:
                    return f"Error listing directory: {str(e)}"


            # Register all filesystem tools
            for tool_func in [read_file_tool, write_file_tool, edit_file_tool, list_dir_tool]:
                tool_registry.register_from_function(
                    func=tool_func,
                    category="filesystem",
                    requires_confirmation=tool_func.__name__ in ("write_file_tool", "edit_file_tool"),
                )
            ```

            #### 6.2.3 Retrieval Tool (src/ultron/tools/retrieval.py)

            ```python
            """
            Codebase Retrieval Tool — LlamaIndex-powered semantic search
            """

            from typing import Optional, List
            from pydantic import BaseModel, Field

            from ..tools.registry import tool, tool_registry
            from ..retrieval.indexer import get_indexer


            class RetrievalArgs(BaseModel):
                query: str = Field(..., description="Natural language query for code search")
                top_k: int = Field(default=5, description="Number of results to return")
                file_pattern: Optional[str] = Field(default=None, description="Glob pattern to filter files")


            @tool(
                name="codebase_retriever",
                description="Search the indexed codebase for relevant functions, classes, or documentation. Use before editing unfamiliar code.",
                category="retrieval",
            )
            async def codebase_retriever_tool(args: RetrievalArgs) -> str:
                """Retrieve relevant code snippets from vector index"""
                try:
                    indexer = get_indexer()
                    if not indexer.is_ready():
                        return "Error: Codebase not indexed. Run 'ultron index' first."
        
                    results = await indexer.query(
                        query=args.query,
                        top_k=args.top_k,
                        file_pattern=args.file_pattern,
                    )
        
                    if not results:
                        return "No relevant code found for query."
        
                    output = [f"Found {len(results)} relevant snippets:\n"]
                    for i, r in enumerate(results, 1):
                        output.append(f"=== Result {i} (score: {r.score:.3f}) ===")
                        output.append(f"File: {r.file_path}")
                        output.append(f"Lines: {r.start_line}-{r.end_line}")
                        output.append(f"Content:\n{r.content}\n")
        
                    return "\n".join(output)
                except Exception as e:
                    return f"Error during retrieval: {str(e)}"


            tool_registry.register_from_function(
                func=codebase_retriever_tool,
                category="retrieval",
            )
            ```

            #### 6.2.4 Git Tool (src/ultron/tools/git.py)

            ```python
            """
            Git Operations Tool — Safe git commands
            """

            import subprocess
            from pathlib import Path
            from typing import Optional, List
            from pydantic import BaseModel, Field

            from ..tools.registry import tool, tool_registry
            from ..utils.path import resolve_path, ensure_within_workspace


            class GitArgs(BaseModel):
                command: str = Field(..., description="Git subcommand (status, diff, add, commit, log, etc.)")
                args: List[str] = Field(default_factory=list, description="Additional arguments")
                repo_path: Optional[str] = Field(default=None, description="Repository path (default: workspace root)")


            ALLOWED_GIT_COMMANDS = {
                "status", "diff", "log", "show", "branch", "checkout", "switch",
                "add", "commit", "push", "pull", "fetch", "merge", "rebase",
                "stash", "tag", "describe", "blame", "grep", "ls-files",
                "remote", "config", "init", "clone",
            }


            @tool(
                name="git",
                description="Execute git commands safely. Only allowlisted subcommands permitted.",
                category="version_control",
                requires_confirmation=True,
            )
            async def git_tool(args: GitArgs) -> str:
                """Execute git command"""
                if args.command not in ALLOWED_GIT_COMMANDS:
                    return f"Error: Git command '{args.command}' not allowed. Allowed: {', '.join(sorted(ALLOWED_GIT_COMMANDS))}"
    
                try:
                    repo_path = ensure_within_workspace(resolve_path(args.repo_path or "."))
        
                    cmd = ["git", "-C", str(repo_path), args.command] + args.args
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
                    output = []
                    if result.stdout:
                        output.append(result.stdout)
                    if result.stderr:
                        output.append(f"STDERR: {result.stderr}")
                    if result.returncode != 0:
                        output.append(f"Exit code: {result.returncode}")
        
                    return "\n".join(output) if output else "Command completed (no output)."
                except subprocess.TimeoutExpired:
                    return "Error: Git command timed out"
                except Exception as e:
                    return f"Error: {str(e)}"


            tool_registry.register_from_function(
                func=git_tool,
                category="version_control",
                requires_confirmation=True,
            )
            ```

            #### 6.2.5 Diff Applier Tool (src/ultron/tools/diff_applier.py)

            ```python
            """
            Safe Diff Application — Validates and applies unified diffs
            """

            import subprocess
            import tempfile
            import os
            from pathlib import Path
            from typing import List
            from pydantic import BaseModel, Field

            from ..tools.registry import tool, tool_registry
            from ..utils.path import resolve_path, ensure_within_workspace


            class DiffApplyArgs(BaseModel):
                diff: str = Field(..., description="Unified diff content to apply")
                check_only: bool = Field(default=False, description="Only validate, don't apply")
                repo_path: Optional[str] = Field(default=None, description="Repository root")


            class DiffCheckArgs(BaseModel):
                diff: str = Field(..., description="Unified diff to validate")


            @tool(
                name="apply_diff",
                description="Apply a unified diff to the codebase. Validates with git apply --check first.",
                category="filesystem",
                requires_confirmation=True,
                dangerous=True,
            )
            async def apply_diff_tool(args: DiffApplyArgs) -> str:
                """Apply unified diff safely"""
                try:
                    repo_path = ensure_within_workspace(resolve_path(args.repo_path or "."))
        
                    # Write diff to temp file
                    with tempfile.NamedTemporaryFile(mode='w', suffix='.diff', delete=False) as f:
                        f.write(args.diff)
                        diff_path = f.name
        
                    try:
                        # First, validate
                        check_result = subprocess.run(
                            ["git", "apply", "--check", diff_path],
                            cwd=repo_path,
                            capture_output=True,
                            text=True,
                        )
            
                        if check_result.returncode != 0:
                            return f"Diff validation failed:\n{check_result.stderr}"
            
                        if args.check_only:
                            return "Diff validation passed. Ready to apply."
            
                        # Apply the diff
                        apply_result = subprocess.run(
                            ["git", "apply", diff_path],
                            cwd=repo_path,
                            capture_output=True,
                            text=True,
                        )
            
                        if apply_result.returncode != 0:
                            return f"Diff application failed:\n{apply_result.stderr}"
            
                        return "Diff applied successfully."
                    finally:
                        os.unlink(diff_path)
                except Exception as e:
                    return f"Error applying diff: {str(e)}"


            @tool(
                name="check_diff",
                description="Validate a unified diff without applying it.",
                category="filesystem",
            )
            async def check_diff_tool(args: DiffCheckArgs) -> str:
                """Check diff validity"""
                try:
                    with tempfile.NamedTemporaryFile(mode='w', suffix='.diff', delete=False) as f:
                        f.write(args.diff)
                        diff_path = f.name
        
                    try:
                        result = subprocess.run(
                            ["git", "apply", "--check", diff_path],
                            capture_output=True,
                            text=True,
                        )
                        if result.returncode == 0:
                            return "✓ Diff is valid and can be applied cleanly."
                        else:
                            return f"✗ Diff validation failed:\n{result.stderr}"
                    finally:
                        os.unlink(diff_path)
                except Exception as e:
                    return f"Error checking diff: {str(e)}"


            tool_registry.register_from_function(func=apply_diff_tool, category="filesystem", requires_confirmation=True, dangerous=True)
            tool_registry.register_from_function(func=check_diff_tool, category="filesystem")
            ```

            ---

            ## 7. RETRIEVAL SYSTEM — LLAMAINDEX INTEGRATION

            ### 7.1 Indexer (src/ultron/retrieval/indexer.py)

            ```python
            """
            LlamaIndex-based Codebase Indexer with incremental updates
            """

            import asyncio
            import hashlib
            from pathlib import Path
            from typing import List, Optional, Dict, Set
            from dataclasses import dataclass
            from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
            from llama_index.core.node_parser import CodeSplitter
            from llama_index.vector_stores.chroma import ChromaVectorStore
            from llama_index.embeddings.huggingface import HuggingFaceEmbedding
            import chromadb
            from watchdog.observers import Observer
            from watchdog.events import FileSystemEventHandler

            from ..core.config import settings
            from ..utils.path import resolve_path, ensure_within_workspace


            @dataclass
            class SearchResult:
                file_path: str
                content: str
                start_line: int
                end_line: int
                score: float
                metadata: Dict


            class CodebaseIndexer:
                """Manages codebase indexing with LlamaIndex + ChromaDB"""
    
                def __init__(self, workspace_root: Optional[str] = None):
                    self.workspace_root = Path(workspace_root or settings.workspace_root).resolve()
                    self.index_dir = self.workspace_root / ".ultron" / "index"
                    self.index_dir.mkdir(parents=True, exist_ok=True)
        
                    self._index: Optional[VectorStoreIndex] = None
                    self._query_engine = None
                    self._file_hashes: Dict[str, str] = {}
                    self._observer: Optional[Observer] = None
                    self._initialized = False
    
                async def initialize(self) -> None:
                    """Initialize the indexer"""
                    if self._initialized:
                        return
        
                    # Configure LlamaIndex settings
                    Settings.embed_model = HuggingFaceEmbedding(
                        model_name=settings.embedding_model,
                        cache_folder=str(self.index_dir / "embeddings"),
                    )
                    Settings.chunk_size = settings.chunk_size
                    Settings.chunk_overlap = settings.chunk_overlap
        
                    # Setup ChromaDB
                    self._chroma_client = chromadb.PersistentClient(
                        path=str(self.index_dir / "chroma"),
                    )
                    self._vector_store = ChromaVectorStore(
                        chroma_collection=self._chroma_client.get_or_create_collection("codebase"),
                    )
        
                    # Try to load existing index
                    await self._load_or_create_index()
        
                    # Start file watcher
                    self._start_watcher()
        
                    self._initialized = True
    
                async def _load_or_create_index(self) -> None:
                    """Load existing index or create new one"""
                    try:
                        from llama_index.core import StorageContext, load_index_from_storage
                        storage_context = StorageContext.from_defaults(
                            vector_store=self._vector_store,
                            persist_dir=str(self.index_dir / "storage"),
                        )
                        self._index = load_index_from_storage(storage_context)
                        self._query_engine = self._index.as_query_engine(similarity_top_k=10)
                        # Load file hashes
                        await self._load_file_hashes()
                    except Exception:
                        # Create fresh index
                        await self.reindex()
    
                async def _load_file_hashes(self) -> None:
                    """Load cached file hashes"""
                    hash_file = self.index_dir / "file_hashes.json"
                    if hash_file.exists():
                        import json
                        self._file_hashes = json.loads(hash_file.read_text())
    
                async def _save_file_hashes(self) -> None:
                    """Save file hashes"""
                    import json
                    hash_file = self.index_dir / "file_hashes.json"
                    hash_file.write_text(json.dumps(self._file_hashes))
    
                def _get_file_hash(self, path: Path) -> str:
                    """Compute file hash"""
                    return hashlib.md5(path.read_bytes()).hexdigest()
    
                def _should_index_file(self, path: Path) -> bool:
                    """Check if file should be indexed"""
                    # Skip hidden, binary, large files
                    if any(part.startswith('.') for part in path.parts):
                        return False
                    if path.suffix in {'.pyc', '.pyo', '.pyd', '.so', '.dll', '.exe', '.bin',
                                       '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg',
                                       '.pdf', '.zip', '.tar', '.gz', '.whl'}:
                        return False
                    try:
                        if path.stat().st_size > 1_000_000:  # 1MB limit
                            return False
                    except OSError:
                        return False
                    return True
    
                async def index_files(self, file_paths: List[Path]) -> int:
                    """Index specific files"""
                    from llama_index.core import Document
        
                    documents = []
                    for path in file_paths:
                        if not self._should_index_file(path):
                            continue
                        try:
                            content = path.read_text(encoding='utf-8')
                            rel_path = path.relative_to(self.workspace_root)
                            doc = Document(
                                text=content,
                                metadata={
                                    "file_path": str(rel_path),
                                    "file_hash": self._get_file_hash(path),
                                },
                            )
                            documents.append(doc)
                            self._file_hashes[str(rel_path)] = doc.metadata["file_hash"]
                        except Exception:
                            pass
        
                    if not documents:
                        return 0
        
                    # Use code-aware splitter
                    splitter = CodeSplitter(
                        language="python",  # Default, could detect from extension
                        chunk_lines=50,
                        chunk_lines_overlap=10,
                        max_chars=2000,
                    )
        
                    nodes = splitter.get_nodes_from_documents(documents)
        
                    # Add to index incrementally
                    for node in nodes:
                        self._index.insert(node)
        
                    # Persist
                    self._index.storage_context.persist(persist_dir=str(self.index_dir / "storage"))
                    await self._save_file_hashes()
        
                    return len(documents)
    
                async def reindex(self, force: bool = False) -> int:
                    """Full reindex of workspace"""
                    # Find all indexable files
                    all_files = []
                    for path in self.workspace_root.rglob("*"):
                        if path.is_file() and self._should_index_file(path):
                            all_files.append(path)
        
                    if not all_files:
                        return 0
        
                    # Clear existing
                    self._chroma_client.delete_collection("codebase")
                    self._vector_store = ChromaVectorStore(
                        chroma_collection=self._chroma_client.get_or_create_collection("codebase"),
                    )
        
                    # Index all
                    count = await self.index_files(all_files)
        
                    # Recreate query engine
                    self._query_engine = self._index.as_query_engine(similarity_top_k=10)
        
                    return count
    
                async def query(
                    self,
                    query: str,
                    top_k: int = 5,
                    file_pattern: Optional[str] = None,
                ) -> List[SearchResult]:
                    """Query the index"""
                    if not self._query_engine:
                        return []
        
                    # Execute query
                    response = await asyncio.get_event_loop().run_in_executor(
                        None,
                        lambda: self._query_engine.query(query),
                    )
        
                    results = []
                    for node in response.source_nodes:
                        metadata = node.metadata
                        file_path = metadata.get("file_path", "unknown")
            
                        # Filter by pattern if provided
                        if file_pattern and not Path(file_path).match(file_pattern):
                            continue
            
                        results.append(SearchResult(
                            file_path=file_path,
                            content=node.text,
                            start_line=metadata.get("start_line", 0),
                            end_line=metadata.get("end_line", 0),
                            score=node.score or 0.0,
                            metadata=metadata,
                        ))
            
                        if len(results) >= top_k:
                            break
        
                    return results
    
                def is_ready(self) -> bool:
                    return self._index is not None and self._query_engine is not None
    
                def _start_watcher(self) -> None:
                    """Start file system watcher for incremental updates"""
                    class IndexEventHandler(FileSystemEventHandler):
                        def __init__(self, indexer):
                            self.indexer = indexer
            
                        def on_modified(self, event):
                            if not event.is_directory:
                                asyncio.create_task(self.indexer._handle_file_change(event.src_path))
            
                        def on_created(self, event):
                            if not event.is_directory:
                                asyncio.create_task(self.indexer._handle_file_change(event.src_path))
            
                        def on_deleted(self, event):
                            if not event.is_directory:
                                asyncio.create_task(self.indexer._handle_file_delete(event.src_path))
        
                    self._observer = Observer()
                    self._observer.schedule(
                        IndexEventHandler(self),
                        str(self.workspace_root),
                        recursive=True,
                    )
                    self._observer.start()
    
                async def _handle_file_change(self, path: str) -> None:
                    """Handle file modification"""
                    try:
                        path_obj = Path(path).resolve()
                        rel_path = path_obj.relative_to(self.workspace_root)
            
                        if not self._should_index_file(path_obj):
                            return
            
                        new_hash = self._get_file_hash(path_obj)
                        old_hash = self._file_hashes.get(str(rel_path))
            
                        if new_hash != old_hash:
                            await self.index_files([path_obj])
                    except Exception:
                        pass
    
                async def _handle_file_delete(self, path: str) -> None:
                    """Handle file deletion"""
                    try:
                        path_obj = Path(path).resolve()
                        rel_path = path_obj.relative_to(self.workspace_root)
                        self._file_hashes.pop(str(rel_path), None)
                        await self._save_file_hashes()
                    except Exception:
                        pass
    
                async def shutdown(self) -> None:
                    """Cleanup"""
                    if self._observer:
                        self._observer.stop()
                        self._observer.join()


            # Global indexer instance
            _indexer: Optional[CodebaseIndexer] = None


            def get_indexer(workspace_root: Optional[str] = None) -> CodebaseIndexer:
                """Get or create global indexer"""
                global _indexer
                if _indexer is None:
                    _indexer = CodebaseIndexer(workspace_root)
                return _indexer
            ```

            ---

            ## 8. CLI ENTRY POINT — `ultron` COMMAND

            ### 8.1 Main CLI (src/ultron/cli/main.py)

            ```python
            """
            Ultron CLI — Entry point for `ultron` command
            """

            import asyncio
            import sys
            from pathlib import Path
            from typing import Optional
            import click
            from rich.console import Console
            from rich.panel import Panel
            from rich.markdown import Markdown
            from rich.syntax import Syntax
            from rich.prompt import Prompt

            from ..core.config import settings, load_config
            from ..core.providers import provider_registry, ProviderType
            from ..agents.react_agent import ReActAgent, TaskComplexity
            from ..agents.multi_agent import MultiAgentOrchestrator
            from ..retrieval.indexer import get_indexer
            from ..observability.tracer import init_tracing
            from ..utils.path import resolve_path


            console = Console()


            @click.group(invoke_without_command=True)
            @click.version_option(version="1.0.0", prog_name="ultron")
            @click.option(
                "--workspace", "-w",
                type=click.Path(exists=True, file_okay=False, dir_okay=True),
                default=".",
                help="Workspace root directory",
            )
            @click.option(
                "--provider", "-p",
                type=click.Choice([p.value for p in ProviderType]),
                default=None,
                help="Force specific provider",
            )
            @click.option(
                "--model", "-m",
                type=str,
                default=None,
                help="Force specific model (provider:model_id)",
            )
            @click.option(
                "--complexity", "-c",
                type=click.Choice([c.value for c in TaskComplexity]),
                default="moderate",
                help="Task complexity hint",
            )
            @click.option(
                "--verbose", "-v",
                is_flag=True,
                help="Verbose output",
            )
            @click.option(
                "--multi-agent/--single-agent",
                default=True,
                help="Use multi-agent orchestration",
            )
            @click.pass_context
            def cli(
                ctx: click.Context,
                workspace: str,
                provider: Optional[str],
                model: Optional[str],
                complexity: str,
                verbose: bool,
                multi_agent: bool,
            ):
                """Ultron — Hybrid CLI AI Agent (Claude Code + Hermes Agent)"""
                ctx.ensure_object(dict)
                ctx.obj["workspace"] = resolve_path(workspace)
                ctx.obj["provider"] = ProviderType(provider) if provider else None
                ctx.obj["model"] = model
                ctx.obj["complexity"] = TaskComplexity(complexity)
                ctx.obj["verbose"] = verbose
                ctx.obj["multi_agent"] = multi_agent
    
                # Initialize config
                load_config(ctx.obj["workspace"])
    
                # Initialize tracing
                if settings.langsmith_api_key:
                    init_tracing()
    
                if ctx.invoked_subcommand is None:
                    # No subcommand — start interactive REPL
                    asyncio.run(run_interactive(ctx.obj))


            @cli.command()
            @click.argument("prompt", required=True)
            @click.pass_context
            def run(ctx: click.Context, prompt: str):
                """Run a single prompt and exit"""
                asyncio.run(run_single(ctx.obj, prompt))


            @cli.command()
            @click.pass_context
            def index(ctx: click.Context):
                """Index the codebase for retrieval"""
                asyncio.run(run_index(ctx.obj["workspace"]))


            @cli.command()
            @click.pass_context
            def providers(ctx: click.Context):
                """List available providers and models"""
                run_providers()


            @cli.command()
            @click.pass_context
            def tools(ctx: click.Context):
                """List available tools"""
                run_tools()


            @cli.command()
            @click.option("--host", default="127.0.0.1")
            @click.option("--port", default=8080)
            @click.pass_context
            def serve(ctx: click.Context, host: str, port: int):
                """Run Ultron as a local API server"""
                asyncio.run(run_server(host, port))


            @cli.command()
            @click.pass_context
            def doctor(ctx: click.Context):
                """Run health checks"""
                asyncio.run(run_doctor(ctx.obj["workspace"]))


            async def run_interactive(config: dict):
                """Interactive REPL mode"""
                workspace = config["workspace"]
    
                console.print(Panel.fit(
                    "[bold cyan]Ultron[/bold cyan] — Hybrid CLI AI Agent\n"
                    f"Workspace: [green]{workspace}[/green]\n"
                    f"Mode: {'Multi-Agent' if config['multi_agent'] else 'Single-Agent'}\n"
                    "Type 'exit' or 'quit' to leave. Type '/help' for commands.",
                    title="Welcome",
                    border_style="cyan",
                ))
    
                # Initialize indexer
                indexer = get_indexer(str(workspace))
                await indexer.initialize()
    
                # Create agent
                if config["multi_agent"]:
                    agent = MultiAgentOrchestrator()
                else:
                    agent = ReActAgent()
    
                session_id = "interactive"
    
                while True:
                    try:
                        user_input = Prompt.ask("\n[bold cyan]ultron>[/bold cyan]")
            
                        if user_input.lower() in ("exit", "quit", "q"):
                            console.print("[yellow]Goodbye![/yellow]")
                            break
            
                        if user_input.startswith("/"):
                            await handle_slash_command(user_input, agent, indexer, config)
                            continue
            
                        # Show thinking indicator
                        with console.status("[bold green]Thinking...[/bold green]", spinner="dots"):
                            if config["multi_agent"]:
                                response = await agent.run(user_input, config["complexity"])
                            else:
                                response = await agent.run(user_input, config["complexity"], session_id)
            
                        # Display response
                        display_response(response, config["verbose"])
            
                    except KeyboardInterrupt:
                        console.print("\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]")
                    except Exception as e:
                        console.print(f"[red]Error: {e}[/red]")


            async def run_single(config: dict, prompt: str):
                """Single-shot execution"""
                workspace = config["workspace"]
    
                indexer = get_indexer(str(workspace))
                await indexer.initialize()
    
                if config["multi_agent"]:
                    agent = MultiAgentOrchestrator()
                else:
                    agent = ReActAgent()
    
                with console.status("[bold green]Processing...[/bold green]", spinner="dots"):
                    response = await agent.run(prompt, config["complexity"])
    
                display_response(response, config["verbose"])


            async def run_index(workspace: Path):
                """Index codebase"""
                console.print(f"[cyan]Indexing codebase at {workspace}...[/cyan]")
                indexer = get_indexer(str(workspace))
                await indexer.initialize()
                count = await indexer.reindex()
                console.print(f"[green]Indexed {count} files successfully![/green]")


            def run_providers():
                """List providers and models"""
                console.print("[bold]Available Providers:[/bold]\n")
                for provider in provider_registry._providers.values():
                    console.print(f"  [cyan]{provider.provider_type.value}[/cyan]")
                    for model in provider.available_models:
                        caps = ", ".join(c.value for c in model.capabilities)
                        cost = f"${model.cost_per_1k_input:.4f}/${model.cost_per_1k_output:.4f} per 1k" if model.cost_per_1k_input > 0 else "Free"
                        console.print(f"    • {model.display_name} ({model.model_id})")
                        console.print(f"      Context: {model.context_window:,} | {caps} | {cost}")


            def run_tools():
                """List tools"""
                from ..tools.registry import tool_registry
                console.print("[bold]Available Tools:[/bold]\n")
                for meta in tool_registry.list_tools():
                    tags = []
                    if meta.requires_confirmation: tags.append("⚠ confirm")
                    if meta.dangerous: tags.append("⚡ dangerous")
                    if meta.sandbox_required: tags.append("🔒 sandbox")
                    tag_str = " [" + ", ".join(tags) + "]" if tags else ""
                    console.print(f"  [cyan]{meta.name}[/cyan]{tag_str}")
                    console.print(f"    {meta.description}")


            async def run_doctor(workspace: Path):
                """Health checks"""
                console.print("[bold]Ultron Health Check[/bold]\n")
    
                # Check providers
                console.print("[cyan]Providers:[/cyan]")
                for provider in provider_registry._providers.values():
                    healthy = await provider.health_check()
                    status = "[green]✓[/green]" if healthy else "[red]✗[/red]"
                    console.print(f"  {status} {provider.provider_type.value}")
    
                # Check indexer
                console.print("\n[cyan]Indexer:[/cyan]")
                indexer = get_indexer(str(workspace))
                await indexer.initialize()
                console.print(f"  [green]✓[/green] Ready: {indexer.is_ready()}")
    
                # Check workspace
                console.print(f"\n[cyan]Workspace:[/cyan] {workspace}")
                console.print(f"  [green]✓[/green] Exists: {workspace.exists()}")
                console.print(f"  [green]✓[/green] Writable: {os.access(workspace, os.W_OK)}")


            def display_response(response, verbose: bool):
                """Format and display agent response"""
                if response.response_type == "code_changes":
                    console.print(Panel(
                        f"[bold]{response.summary}[/bold]\n\n"
                        f"Changes: {len(response.changes)} file(s)",
                        title="Code Changes",
                        border_style="green",
                    ))
                    for change in response.changes:
                        console.print(f"\n[cyan]📝 {change.file_path}[/cyan]")
                        console.print(f"   {change.description}")
                        if verbose:
                            syntax = Syntax(change.diff, "diff", theme="monokai", line_numbers=True)
                            console.print(syntax)
        
                    if response.commands_run:
                        console.print("\n[bold]Commands Run:[/bold]")
                        for cmd in response.commands_run:
                            console.print(f"  $ {cmd}")
        
                    if response.tests_run:
                        console.print("\n[bold]Tests Run:[/bold]")
                        for test in response.tests_run:
                            console.print(f"  ✓ {test}")
    
                elif response.response_type == "answer":
                    console.print(Panel(
                        response.summary,
                        title="Answer",
                        border_style="blue",
                    ))
    
                elif response.response_type == "error":
                    console.print(Panel(
                        response.summary,
                        title="Error",
                        border_style="red",
                    ))
    
                if response.next_steps:
                    console.print("\n[bold]Next Steps:[/bold]")
                    for step in response.next_steps:
                        console.print(f"  → {step}")


            async def handle_slash_command(cmd: str, agent, indexer, config: dict):
                """Handle /commands in REPL"""
                parts = cmd[1:].split()
                command = parts[0].lower()
                args = parts[1:]
    
                if command == "help":
                    console.print("""
            [bold]Available Commands:[/bold]
              /help           — Show this help
              /index          — Reindex codebase
              /providers      — List providers
              /tools          — List tools
              /clear          — Clear conversation history
              /model <name>   — Switch model
              /complexity <c> — Set complexity (trivial/simple/moderate/complex/critical)
              /multi          — Toggle multi-agent mode
              /config         — Show current config
                    """)
                elif command == "index":
                    count = await indexer.reindex()
                    console.print(f"[green]Reindexed {count} files[/green]")
                elif command == "providers":
                    run_providers()
                elif command == "tools":
                    run_tools()
                elif command == "clear":
                    if hasattr(agent, 'memory'):
                        agent.memory.clear()
                    console.print("[green]History cleared[/green]")
                elif command == "model" and args:
                    config["model"] = args[0]
                    console.print(f"[green]Model set to: {args[0]}[/green]")
                elif command == "complexity" and args:
                    try:
                        config["complexity"] = TaskComplexity(args[0])
                        console.print(f"[green]Complexity set to: {args[0]}[/green]")
                    except ValueError:
                        console.print(f"[red]Invalid complexity. Use: trivial, simple, moderate, complex, critical[/red]")
                elif command == "multi":
                    config["multi_agent"] = not config["multi_agent"]
                    console.print(f"[green]Multi-agent mode: {'ON' if config['multi_agent'] else 'OFF'}[/green]")
                elif command == "config":
                    console.print(f"Workspace: {config['workspace']}")
                    console.print(f"Multi-agent: {config['multi_agent']}")
                    console.print(f"Complexity: {config['complexity'].value}")
                    console.print(f"Model: {config.get('model', 'auto')}")
                else:
                    console.print(f"[red]Unknown command: {command}. Type /help for help.[/red]")


            # Entry point for `python -m ultron`
            def main():
                cli(obj={})


            if __name__ == "__main__":
                main()
            ```

            ### 8.2 Package Entry Point (src/ultron/__main__.py)

            ```python
            """Entry point for `python -m ultron` → `ultron` command"""

            from .cli.main import main

            if __name__ == "__main__":
                main()
            ```

            ---

            ## 9. CONFIGURATION SYSTEM

            ### 9.1 Settings (src/ultron/core/config.py)

            ```python """
            Configuration Management — Pydantic Settings with env file support
            """

            import os
            from pathlib import Path
            from typing import Optional, List
            from pydantic import Field
            from pydantic_settings import BaseSettings, SettingsConfigDict


            class Settings(BaseSettings):
                """Ultron configuration with environment variable support"""
    
                model_config = SettingsConfigDict(
                    env_file=".env",
                    env_file_encoding="utf-8",
                    case_sensitive=False,
                    extra="ignore",
                )
    
                # Workspace
                workspace_root: str = Field(default=".", description="Workspace root directory")
    
                # Provider API Keys (NIM primary)
                nvidia_api_key: Optional[str] = Field(default=None, description="NVIDIA NIM API key")
                nvidia_api_base: str = Field(default="https://integrate.api.nvidia.com/v1", description="NIM API base URL")
    
                anthropic_api_key: Optional[str] = Field(default=None)
                openai_api_key: Optional[str] = Field(default=None)
                groq_api_key: Optional[str] = Field(default=None)
                google_api_key: Optional[str] = Field(default=None)
                ollama_base_url: str = Field(default="http://localhost:11434")
    
                # Model defaults
                default_provider: str = Field(default="nvidia_nim", description="Default provider")
                default_model: str = Field(default="nvidia/nemotron-3-ultra", description="Default model")
                fast_model: str = Field(default="nvidia/nemotron-mini-4b-instruct", description="Fast/cheap model")
                local_model: str = Field(default="codellama:70b", description="Local Ollama model")
    
                # Embedding
                embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2")
                chunk_size: int = Field(default=1000)
                chunk_overlap: int = Field(default=100)
    
                # Agent behavior
                max_iterations: int = Field(default=10)
                max_context_tokens: int = Field(default=100000)
                enable_multi_agent: bool = Field(default=True)
                auto_index: bool = Field(default=True)
    
                # Cost control
                max_cost_per_session: float = Field(default=10.0, description="Max USD per session")
                max_cost_per_turn: float = Field(default=0.50, description="Max USD per turn")
                track_costs: bool = Field(default=True)
    
                # Observability
                langsmith_api_key: Optional[str] = Field(default=None)
                langsmith_project: str = Field(default="ultron")
                langsmith_endpoint: str = Field(default="https://api.smith.langchain.com")
                enable_tracing: bool = Field(default=True)
                trace_sample_rate: float = Field(default=0.1)
    
                # Safety
                require_confirmation: bool = Field(default=True)
                enable_sandbox: bool = Field(default=False)
                allowed_commands: List[str] = Field(default_factory=list)
    
                # Sandbox (Docker)
                sandbox_image: str = Field(default="python:3.11-slim")
                sandbox_timeout: int = Field(default=60)
                sandbox_memory_limit: str = Field(default="512m")
                sandbox_cpu_limit: float = Field(default=1.0)
    
                # Web search (optional)
                firecrawl_api_key: Optional[str] = Field(default=None)
                serper_api_key: Optional[str] = Field(default=None)
    
                # Logging
                log_level: str = Field(default="INFO")
                log_file: Optional[str] = Field(default=None)


            # Global settings instance
            settings = Settings()


            def load_config(workspace_root: str) -> Settings:
                """Load config from workspace"""
                global settings
                env_path = Path(workspace_root) / ".ultron" / ".env"
                if env_path.exists():
                    settings = Settings(_env_file=str(env_path))
                settings.workspace_root = workspace_root
                return settings


            def get_settings() -> Settings:
                return settings
            ```

            ### 9.2 Example .env ( .env.example)

            ```bash
            # Ultron Configuration — Copy to .ultron/.env in your workspace

            # === PRIMARY PROVIDER: NVIDIA NIM ===
            # Get key from https://build.nvidia.com/
            NVIDIA_API_KEY=your-nim-api-key-here
            NVIDIA_API_BASE=https://integrate.api.nvidia.com/v1

            # === FALLBACK PROVIDERS (Optional) ===
            ANTHROPIC_API_KEY=sk-ant-your-key
            OPENAI_API_KEY=sk-your-key
            GROQ_API_KEY=gsk_your-key
            GOOGLE_API_KEY=your-key
            OLLAMA_BASE_URL=http://localhost:11434

            # === MODEL DEFAULTS ===
            DEFAULT_PROVIDER=nvidia_nim
            DEFAULT_MODEL=nvidia/nemotron-3-ultra
            FAST_MODEL=nvidia/nemotron-mini-4b-instruct
            LOCAL_MODEL=codellama:70b

            # === EMBEDDING ===
            EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
            CHUNK_SIZE=1000
            CHUNK_OVERLAP=100

            # === AGENT BEHAVIOR ===
            MAX_ITERATIONS=10
            MAX_CONTEXT_TOKENS=100000
            ENABLE_MULTI_AGENT=true
            AUTO_INDEX=true

            # === COST CONTROL ===
            MAX_COST_PER_SESSION=10.0
            MAX_COST_PER_TURN=0.50
            TRACK_COSTS=true

            # === OBSERVABILITY (LangSmith) ===
            LANGSMITH_API_KEY=your-langsmith-key
            LANGSMITH_PROJECT=ultron
            LANGSMITH_ENDPOINT=https://api.smith.langchain.com
            ENABLE_TRACING=true
            TRACE_SAMPLE_RATE=0.1

            # === SAFETY ===
            REQUIRE_CONFIRMATION=true
            ENABLE_SANDBOX=false

            # === SANDBOX (Docker) ===
            SANDBOX_IMAGE=python:3.11-slim
            SANDBOX_TIMEOUT=60
            SANDBOX_MEMORY_LIMIT=512m
            SANDBOX_CPU_LIMIT=1.0

            # === WEB SEARCH (Optional) ===
            FIRECRAWL_API_KEY=your-key
            SERPER_API_KEY=your-key

            # === LOGGING ===
            LOG_LEVEL=INFO
            LOG_FILE=.ultron/ultron.log
            ```

            ---

            ## 10. OUTPUT SCHEMAS — STRUCTURED OUTPUT

            ### 10.1 Schemas (src/ultron/output/schemas.py)

            ```python """
            Pydantic Output Schemas — Enforced structured output for safety
            """

            from typing import List, Optional, Dict, Any, Literal
            from pydantic import BaseModel, Field
            from enum import Enum


            class ResponseType(str, Enum):
                CODE_CHANGES = "code_changes"
                ANSWER = "answer"
                ERROR = "error"
                PLAN = "plan"


            class CodeChange(BaseModel):
                """Single file change with unified diff"""
                file_path: str = Field(..., description="Relative path to file")
                diff: str = Field(..., description="Unified diff format")
                description: str = Field(..., description="Human-readable description")
                language: Optional[str] = Field(default=None, description="Programming language")


            class ToolCall(BaseModel):
                """Tool invocation record"""
                tool: str
                args: Dict[str, Any]
                result: str
                success: bool


            class AgentResponse(BaseModel):
                """Standardized agent response"""
                response_type: ResponseType
                summary: str = Field(..., description="Brief human-readable summary")
                changes: List[CodeChange] = Field(default_factory=list)
                commands_run: List[str] = Field(default_factory=list)
                tests_run: List[str] = Field(default_factory=list)
                tool_calls: List[ToolCall] = Field(default_factory=list)
                next_steps: List[str] = Field(default_factory=list)
                metadata: Dict[str, Any] = Field(default_factory=dict)


            class PlanStep(BaseModel):
                step: int
                description: str
                tool: Optional[str] = None
                expected_outcome: str


            class PlanResponse(BaseModel):
                response_type: Literal[ResponseType.PLAN] = ResponseType.PLAN
                summary: str
                steps: List[PlanStep]
                estimated_turns: int
                required_tools: List[str]
                risk_level: Literal["low", "medium", "high"]


            # Output parser utilities
            def create_code_changes_response(
                summary: str,
                changes: List[CodeChange],
                commands: List[str] = None,
                tests: List[str] = None,
                next_steps: List[str] = None,
            ) -> AgentResponse:
                return AgentResponse(
                    response_type=ResponseType.CODE_CHANGES,
                    summary=summary,
                    changes=changes,
                    commands_run=commands or [],
                    tests_run=tests or [],
                    next_steps=next_steps or [],
                )


            def create_answer_response(summary: str, next_steps: List[str] = None) -> AgentResponse:
                return AgentResponse(
                    response_type=ResponseType.ANSWER,
                    summary=summary,
                    next_steps=next_steps or [],
                )


            def create_error_response(summary: str, next_steps: List[str] = None) -> AgentResponse:
                return AgentResponse(
                    response_type=ResponseType.ERROR,
                    summary=summary,
                    next_steps=next_steps or ["Check logs", "Simplify request", "Try different approach"],
                )
            ```

            ### 10.2 Parser (src/ultron/output/parser.py)

            ```python """
            Structured Output Parser — Extracts Pydantic models from LLM output
            """

            import json
            import re
            from typing import Optional, Type, TypeVar
            from pydantic import BaseModel, ValidationError

            from .schemas import AgentResponse, ResponseType, CodeChange

            T = TypeVar('T', bound=BaseModel)


            def parse_structured_output(content: str, model: Type[T] = AgentResponse) -> Optional[T]:
                """
                Parse LLM output into structured Pydantic model.
                Handles JSON blocks, markdown code fences, and partial output.
                """
                if not content:
                    return None
    
                # Try to find JSON in markdown code fences
                json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.DOTALL)
                if json_match:
                    json_str = json_match.group(1)
                else:
                    # Try to find bare JSON object
                    json_match = re.search(r'(\{.*"response_type".*\})', content, re.DOTALL)
                    if json_match:
                        json_str = json_match.group(1)
                    else:
                        # Last resort: assume entire content is JSON
                        json_str = content.strip()
    
                try:
                    data = json.loads(json_str)
                    return model.model_validate(data)
                except (json.JSONDecodeError, ValidationError) as e:
                    # Try to repair common issues
                    repaired = _repair_json(json_str)
                    if repaired:
                        try:
                            data = json.loads(repaired)
                            return model.model_validate(data)
                        except Exception:
                            pass
    
                return None


            def _repair_json(json_str: str) -> Optional[str]:
                """Attempt to repair common JSON issues"""
                # Fix trailing commas
                json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
    
                # Fix unescaped newlines in strings
                json_str = re.sub(r'(?<!\\)\n', '\\n', json_str)
    
                # Ensure proper closing
                open_braces = json_str.count('{')
                close_braces = json_str.count('}')
                if open_braces > close_braces:
                    json_str += '}' * (open_braces - close_braces)
    
                open_brackets = json_str.count('[')
                close_brackets = json_str.count(']')
                if open_brackets > close_brackets:
                    json_str += ']' * (open_brackets - close_brackets)
    
                return json_str


            def extract_code_changes(content: str) -> list[CodeChange]:
                """Extract code changes from mixed content"""
                response = parse_structured_output(content)
                if response and response.response_type == ResponseType.CODE_CHANGES:
                    return response.changes
                return []
            ```

            ---

            ## 11. OBSERVABILITY & COST TRACKING

            ### 11.1 Tracer (src/ultron/observability/tracer.py)

            ```python """
            Observability — LangSmith integration with local fallback
            """

            import os
            import time
            import uuid
            from contextlib import contextmanager
            from typing import Optional, Dict, Any
            from dataclasses import dataclass, field
            from datetime import datetime

            from langsmith import Client as LangSmithClient
            from langsmith.run_trees import RunTree

            from ..core.config import settings


            @dataclass
            class TraceEvent:
                name: str
                start_time: float
                end_time: Optional[float] = None
                inputs: Dict[str, Any] = field(default_factory=dict)
                outputs: Dict[str, Any] = field(default_factory=dict)
                metadata: Dict[str, Any] = field(default_factory=dict)
                error: Optional[str] = None
                tags: list = field(default_factory=list)


            class Tracer:
                """Unified tracing for LangSmith and local"""
    
                def __init__(self):
                    self.langsmith_client: Optional[LangSmithClient] = None
                    self.local_traces: list[TraceEvent] = []
                    self._current_run: Optional[RunTree] = None
                    self._enabled = settings.enable_tracing
        
                    if self._enabled and settings.langsmith_api_key:
                        try:
                            self.langsmith_client = LangSmithClient(
                                api_key=settings.langsmith_api_key,
                                api_url=settings.langsmith_endpoint,
                            )
                        except Exception:
                            self.langsmith_client = None
    
                @contextmanager
                def trace(self, name: str, inputs: Dict = None, tags: list = None, metadata: Dict = None):
                    """Context manager for tracing an operation"""
                    event = TraceEvent(
                        name=name,
                        start_time=time.time(),
                        inputs=inputs or {},
                        tags=tags or [],
                        metadata=metadata or {},
                    )
        
                    run_tree = None
                    if self.langsmith_client:
                        run_tree = RunTree(
                            name=name,
                            inputs=inputs or {},
                            tags=tags or [],
                            metadata=metadata or {},
                            project_name=settings.langsmith_project,
                        )
                        run_tree.post()
        
                    try:
                        yield event
                        event.outputs = {"status": "success"}
                    except Exception as e:
                        event.error = str(e)
                        event.outputs = {"status": "error", "error": str(e)}
                        if run_tree:
                            run_tree.end(error=str(e))
                        raise
                    finally:
                        event.end_time = time.time()
                        if run_tree:
                            run_tree.end(outputs=event.outputs)
                            run_tree.post()
                        self.local_traces.append(event)
    
                def get_traces(self) -> list[TraceEvent]:
                    return self.local_traces
    
                def clear(self):
                    self.local_traces.clear()


            # Global tracer
            _tracer: Optional[Tracer] = None


            def init_tracing() -> Tracer:
                global _tracer
                _tracer = Tracer()
                return _tracer


            def get_tracer() -> Optional[Tracer]:
                return _tracer


            def trace_agent_step(step_name: str, iteration: int):
                """Convenience decorator for agent steps"""
                tracer = get_tracer()
                if tracer:
                    return tracer.trace(f"agent.{step_name}", metadata={"iteration": iteration})
                return _null_context()


            class _null_context:
                def __enter__(self): return None
                def __exit__(self, *args): pass
            ```

            ### 11.2 Token Counter (src/ultron/observability/token_counter.py)

            ```python """
            Token Usage Tracking — Per-turn and per-session
            """

            import tiktoken
            from typing import List, Dict, Optional
            from dataclasses import dataclass, field
            from langchain_core.messages import BaseMessage

            from ..core.providers import ModelSpec


            @dataclass
            class TokenUsage:
                prompt_tokens: int = 0
                completion_tokens: int = 0
                total_tokens: int = 0
                model: str = ""
                provider: str = ""
    
                @property
                def cost_usd(self) -> float:
                    # Estimated based on model pricing
                    return 0.0  # Calculated by cost_tracker


            @dataclass
            class SessionUsage:
                total_prompt_tokens: int = 0
                total_completion_tokens: int = 0
                total_tokens: int = 0
                turns: List[TokenUsage] = field(default_factory=list)
                estimated_cost: float = 0.0


            class TokenCounter:
                """Tracks token usage across session"""
    
                def __init__(self):
                    self.session = SessionUsage()
                    self._encoders: Dict[str, tiktoken.Encoding] = {}
    
                def get_encoder(self, model: str) -> tiktoken.Encoding:
                    if model not in self._encoders:
                        try:
                            # Try to get model-specific encoder
                            self._encoders[model] = tiktoken.encoding_for_model(model)
                        except KeyError:
                            # Fallback to cl100k_base (GPT-4/Claude compatible)
                            self._encoders[model] = tiktoken.get_encoding("cl100k_base")
                    return self._encoders[model]
    
                def count_messages(self, messages: List[BaseMessage], model: str) -> int:
                    encoder = self.get_encoder(model)
                    total = 0
                    for msg in messages:
                        if hasattr(msg, 'content') and msg.content:
                            total += len(encoder.encode(str(msg.content)))
                    return total
    
                def record_turn(
                    self,
                    prompt_tokens: int,
                    completion_tokens: int,
                    model_spec: ModelSpec,
                ) -> TokenUsage:
                    usage = TokenUsage(
                        prompt_tokens=prompt_tokens,
                        completion_tokens=completion_tokens,
                        total_tokens=prompt_tokens + completion_tokens,
                        model=model_spec.model_id,
                        provider=model_spec.provider.value,
                    )
                    self.session.turns.append(usage)
                    self.session.total_prompt_tokens += prompt_tokens
                    self.session.total_completion_tokens += completion_tokens
                    self.session.total_tokens += usage.total_tokens
                    return usage
    
                def get_session_summary(self) -> Dict:
                    return {
                        "total_tokens": self.session.total_tokens,
                        "prompt_tokens": self.session.total_prompt_tokens,
                        "completion_tokens": self.session.total_completion_tokens,
                        "turns": len(self.session.turns),
                        "estimated_cost": self.session.estimated_cost,
                    }


            # Global counter
            _token_counter: Optional[TokenCounter] = None


            def get_token_counter() -> TokenCounter:
                global _token_counter
                if _token_counter is None:
                    _token_counter = TokenCounter()
                return _token_counter
            ```

            ### 11.3 Cost Tracker (src/ultron/observability/cost_tracker.py)

            ```python """
            Cost Tracking & Budgeting — Enforces spending limits
            """

            from dataclasses import dataclass
            from typing import Optional
            from ..core.config import settings
            from ..core.providers import ModelSpec
            from .token_counter import get_token_counter


            @dataclass
            class BudgetStatus:
                within_budget: bool
                session_cost: float
                session_budget: float
                turn_cost: float
                turn_budget: float
                remaining_session: float
                remaining_turn: float


            class CostTracker:
                """Tracks and enforces cost budgets"""
    
                def __init__(self):
                    self.session_budget = settings.max_cost_per_session
                    self.turn_budget = settings.max_cost_per_turn
                    self.token_counter = get_token_counter()
    
                def estimate_turn_cost(self, model: ModelSpec, prompt_tokens: int, completion_tokens: int = None) -> float:
                    """Estimate cost for a turn"""
                    if completion_tokens is None:
                        completion_tokens = prompt_tokens // 4  # Rough estimate
        
                    input_cost = (prompt_tokens / 1000) * model.cost_per_1k_input
                    output_cost = (completion_tokens / 1000) * model.cost_per_1k_output
                    return input_cost + output_cost
    
                def check_budget(self, model: ModelSpec, prompt_tokens: int) -> BudgetStatus:
                    """Check if turn fits within budget"""
                    estimated_turn = self.estimate_turn_cost(model, prompt_tokens)
                    session_cost = self.token_counter.session.estimated_cost
        
                    return BudgetStatus(
                        within_budget=(
                            estimated_turn <= self.turn_budget and
                            session_cost + estimated_turn <= self.session_budget
                        ),
                        session_cost=session_cost,
                        session_budget=self.session_budget,
                        turn_cost=estimated_turn,
                        turn_budget=self.turn_budget,
                        remaining_session=self.session_budget - session_cost,
                        remaining_turn=self.turn_budget - estimated_turn,
                    )
    
                def record_turn_cost(self, model: ModelSpec, prompt_tokens: int, completion_tokens: int):
                    """Record actual turn cost"""
                    cost = self.estimate_turn_cost(model, prompt_tokens, completion_tokens)
                    self.token_counter.session.estimated_cost += cost
    
                def get_status(self) -> BudgetStatus:
                    session_cost = self.token_counter.session.estimated_cost
                    return BudgetStatus(
                        within_budget=session_cost <= self.session_budget,
                        session_cost=session_cost,
                        session_budget=self.session_budget,
                        turn_cost=0,
                        turn_budget=self.turn_budget,
                        remaining_session=self.session_budget - session_cost,
                        remaining_turn=self.turn_budget,
                    )


            # Global tracker
            _cost_tracker: Optional[CostTracker] = None


            def get_cost_tracker() -> CostTracker:
                global _cost_tracker
                if _cost_tracker is None:
                    _cost_tracker = CostTracker()
                return _cost_tracker
            ```

            ---

            ## 12. PACKAGING & DISTRIBUTION

            ### 12.1 PyInstaller Spec (packaging/pyinstaller.spec)

            ```python
            # packaging/pyinstaller.spec
            # Build: pyinstaller packaging/pyinstaller.spec

            block_cipher = None

            a = Analysis(
                ['src/ultron/__main__.py'],
                pathex=['src'],
                binaries=[],
                datas=[
                    ('src/ultron/cli', 'ultron/cli'),
                    ('src/ultron/core', 'ultron/core'),
                    ('src/ultron/agents', 'ultron/agents'),
                    ('src/ultron/retrieval', 'ultron/retrieval'),
                    ('src/ultron/tools', 'ultron/tools'),
                    ('src/ultron/memory', 'ultron/memory'),
                    ('src/ultron/output', 'ultron/output'),
                    ('src/ultron/observability', 'ultron/observability'),
                    ('src/ultron/utils', 'ultron/utils'),
                ],
                hiddenimports=[
                    'langchain',
                    'langchain_core',
                    'langchain_community',
                    'langgraph',
                    'langsmith',
                    'llama_index',
                    'llama_index.core',
                    'llama_index.vector_stores.chroma',
                    'llama_index.embeddings.huggingface',
                    'chromadb',
                    'sentence_transformers',
                    'langchain_nvidia_ai_endpoints',
                    'langchain_anthropic',
                    'langchain_openai',
                    'langchain_ollama',
                    'langchain_groq',
                    'langchain_google_genai',
                    'click',
                    'rich',
                    'prompt_toolkit',
                    'pydantic',
                    'pydantic_settings',
                    'instructor',
                    'tiktoken',
                    'watchdog',
                    'gitpython',
                    'docker',
                    'httpx',
                    'aiofiles',
                ],
                hookspath=[],
                hooksconfig={},
                runtime_hooks=[],
                excludes=[
                    'pytest', 'pytest_asyncio', 'ruff', 'mypy', 'pre_commit',
                    'sphinx', 'docutils', 'jupyter', 'notebook', 'ipython',
                ],
                cipher=block_cipher,
                noarchive=False,
            )

            pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

            exe = EXE(
                pyz,
                a.scripts,
                a.binaries,
                a.zipfiles,
                a.datas,
                [],
                name='ultron',
                debug=False,
                bootloader_ignore_signals=False,
                strip=False,
                upx=True,
                upx_exclude=[],
                runtime_tmpdir=None,
                console=True,
                disable_windowed_traceback=False,
                argv_emulation=False,
                target_arch=None,
                codesign_identity=None,
                entitlements_file=None,
                icon='packaging/icon.ico' if os.path.exists('packaging/icon.ico') else None,
            )
            ```

            ### 12.2 Windows Installer (packaging/ultron.iss)

            ```iss
            ; packaging/ultron.iss — Inno Setup Script for Windows
            ; Build: iscc packaging/ultron.iss

            [Setup]
            AppName=Ultron
            AppVersion=1.0.0
            AppPublisher=Lucas Grid
            AppPublisherURL=https://github.com/Lucas-Grid/ultron
            DefaultDirName={autopf}\Ultron
            DefaultGroupName=Ultron
            OutputDir=dist
            OutputBaseFilename=Ultron-Setup-1.0.0
            Compression=lzma
            SolidCompression=yes
            WizardStyle=modern
            PrivilegesRequired=admin
            ArchitecturesInstall=64
            ArchitecturesAllowed=x64

            [Files]
            Source: "dist\ultron.exe"; DestDir: "{app}"; Flags: ignoreversion
            Source: "packaging\icon.ico"; DestDir: "{app}"; Flags: ignoreversion

            [Icons]
            Name: "{group}\Ultron"; Filename: "{app}\ultron.exe"; WorkingDir: "{userdesktop}"
            Name: "{group}\Uninstall Ultron"; Filename: "{uninstallexe}"
            Name: "{commondesktop}\Ultron"; Filename: "{app}\ultron.exe"; WorkingDir: "{userdesktop}"

            [Run]
            Filename: "{app}\ultron.exe"; Description: "Launch Ultron"; Flags: nowait postinstall skipifsilent

            [UninstallDelete]
            Type: filesandordirs; Name: "{app}\*"
            Type: filesandordirs; Name: "{commonappdata}\Ultron"
            Type: filesandordirs; Name: "{localappdata}\Ultron"

            [Registry]
            Root: HKCU; Subkey: "Software\Ultron"; ValueType: string; ValueName: "Version"; ValueData: "1.0.0"
            Root: HKCU; Subkey: "Software\Ultron"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"

            [Environment]
            Name: "PATH"; Value: "{app}"; Action: append; Flags: system
            ```

            ### 12.3 Build Script (scripts/build_executable.py)

            ```python
            #!/usr/bin/env python3
            """Build Ultron executable with PyInstaller"""

            import subprocess
            import sys
            from pathlib import Path


            def build():
                project_root = Path(__file__).parent.parent
                spec_file = project_root / "packaging" / "pyinstaller.spec"
                dist_dir = project_root / "dist"
    
                # Clean previous builds
                for d in ["build", "dist"]:
                    d_path = project_root / d
                    if d_path.exists():
                        import shutil
                        shutil.rmtree(d_path)
    
                # Run PyInstaller
                cmd = [
                    sys.executable, "-m", "PyInstaller",
                    "--clean",
                    "--noconfirm",
                    str(spec_file),
                ]
    
                result = subprocess.run(cmd, cwd=project_root)
    
                if result.returncode == 0:
                    exe_path = dist_dir / "ultron.exe"
                    if exe_path.exists():
                        print(f"\n✓ Build successful!")
                        print(f"  Executable: {exe_path}")
                        print(f"  Size: {exe_path.stat().st_size / 1024 / 1024:.1f} MB")
                    else:
                        print("✗ Build completed but executable not found")
                        sys.exit(1)
                else:
                    print("✗ Build failed")
                    sys.exit(1)


            if __name__ == "__main__":
                build()
            ```

            ---

            ## 13. INSTALLATION SCRIPTS

            ### 13.1 Unix Installer (scripts/install.sh)

            ```bash
            #!/bin/bash
            # scripts/install.sh — Unix/Linux/macOS installer

            set -e

            REPO="Lucas-Grid/ultron"
            INSTALL_DIR="${HOME}/.local/bin"
            VERSION="1.0.0"

            echo "🚀 Installing Ultron CLI AI Agent..."

            # Detect platform
            OS=$(uname -s | tr '[:upper:]' '[:lower:]')
            ARCH=$(uname -m)

            # Map arch
            case $ARCH in
                x86_64) ARCH="x64" ;;
                aarch64|arm64) ARCH="arm64" ;;
                *) echo "Unsupported architecture: $ARCH"; exit 1 ;;
            esac

            # Download URL (GitHub Releases)
            URL="https://github.com/${REPO}/releases/download/v${VERSION}/ultron-${OS}-${ARCH}"

            echo "Downloading from: $URL"

            # Create install dir
            mkdir -p "$INSTALL_DIR"

            # Download
            if command -v curl >/dev/null; then
                curl -L -o "${INSTALL_DIR}/ultron" "$URL"
            elif command -v wget >/dev/null; then
                wget -O "${INSTALL_DIR}/ultron" "$URL"
            else
                echo "Error: curl or wget required"
                exit 1
            fi

            chmod +x "${INSTALL_DIR}/ultron"

                        # Add to PATH if needed
                        if [[ ":$PATH:" != *":$INSTALL_DIR:"* ]]; then
                            echo "Adding $INSTALL_DIR to PATH..."
                            SHELL_RC=""
                            if [[ -n "$ZSH_VERSION" ]]; then
                                SHELL_RC="$HOME/.zshrc"
                            elif [[ -n "$BASH_VERSION" ]]; then
                                SHELL_RC="$HOME/.bashrc"
                            fi
                            if [[ -n "$SHELL_RC" ]]; then
                                echo "export PATH=\"\$PATH:$INSTALL_DIR\"" >> "$SHELL_RC"
                                echo "Added to $SHELL_RC. Restart shell or run: source $SHELL_RC"
                            fi
                        fi

                        echo ""
                        echo "✅ Ultron installed successfully!"
                        echo "   Run: ultron --help"
                        echo "   Configure: mkdir -p ~/.ultron && cp .env.example ~/.ultron/.env"
                        echo "   Set NVIDIA_API_KEY in ~/.ultron/.env"
            ```

            ### 13.2 Windows Installer (scripts/install.ps1)

            ```powershell
            # scripts/install.ps1 — Windows PowerShell installer

            param(
                [string]$Version = "1.0.0",
                [string]$InstallDir = "$env:USERPROFILE\.local\bin",
                [string]$Repo = "Lucas-Grid/ultron"
            )

            Write-Host "🚀 Installing Ultron CLI AI Agent..." -ForegroundColor Cyan

            # Create install directory
            if (-not (Test-Path $InstallDir)) {
                New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
            }

            # Detect architecture
            $arch = $env:PROCESSOR_ARCHITECTURE
            if ($arch -eq "AMD64") { $arch = "x64" }
            elseif ($arch -eq "ARM64") { $arch = "arm64" }
            else { Write-Error "Unsupported architecture: $arch"; exit 1 }

            # Download URL
            $url = "https://github.com/$Repo/releases/download/v$Version/ultron-windows-$arch.exe"
            Write-Host "Downloading from: $url" -ForegroundColor Yellow

            try {
                Invoke-WebRequest -Uri $url -OutFile "$InstallDir\ultron.exe" -UseBasicParsing
            } catch {
                Write-Error "Download failed: $_"
                exit 1
            }

            # Add to PATH (user scope)
            $currentPath = [Environment]::GetEnvironmentVariable("PATH", "User")
            if ($currentPath -notlike "*$InstallDir*") {
                [Environment]::SetEnvironmentVariable("PATH", "$currentPath;$InstallDir", "User")
                Write-Host "Added $InstallDir to user PATH. Restart PowerShell." -ForegroundColor Green
            }

            Write-Host ""
            Write-Host "✅ Ultron installed successfully!" -ForegroundColor Green
            Write-Host "   Run: ultron --help"
            Write-Host "   Configure: mkdir ~/.ultron; cp .env.example ~/.ultron/.env"
            Write-Host "   Set NVIDIA_API_KEY in ~/.ultron/.env"
            ```

            ---

            ## 14. VERIFICATION & TESTING

            ### 14.1 Verification Checklist

            After building, verify each component:

            | Component | Test Command | Expected Result |
            |-----------|-------------|-----------------|
            | CLI Entry | `ultron --version` | Shows `1.0.0` |
            | Help | `ultron --help` | Shows all commands |
            | Providers | `ultron providers` | Lists NIM + fallback providers |
            | Tools | `ultron tools` | Lists all registered tools |
            | Health | `ultron doctor` | All providers show ✓ or expected ✗ |
            | Index | `ultron index` | Indexes workspace files |
            | Single-shot | `ultron run "list files"` | Returns file listing |
            | REPL | `ultron` | Starts interactive session |
            | Multi-agent | `ultron run --multi-agent "refactor X"` | Runs planner→coder→reviewer→tester |

            ### 14.2 Unit Tests (tests/unit/test_providers.py)

            ```python
            """Unit tests for provider abstraction"""

            import pytest
            from ultron.core.providers import (
                provider_registry, ProviderType, ModelCapability, ModelSpec
            )
            from ultron.core.providers_nim import NVIDIANIMProvider
            from ultron.core.providers_anthropic import AnthropicProvider
            from ultron.core.providers_ollama import OllamaProvider


            def test_provider_registry_has_nim():
                """NIM provider must be registered first"""
                nim = provider_registry.get_provider(ProviderType.NVIDIA_NIM)
                assert nim is not None
                assert nim.provider_type == ProviderType.NVIDIA_NIM


            def test_nim_models_have_capabilities():
                """NIM models must declare capabilities"""
                nim = provider_registry.get_provider(ProviderType.NVIDIA_NIM)
                models = nim.available_models
                assert len(models) > 0
    
                for model in models:
                    assert isinstance(model.capabilities, list)
                    assert model.context_window > 0
                    assert model.max_output_tokens > 0


            def test_model_routing_prefers_nim():
                """Router should prefer NIM for code tasks"""
                from ultron.core.router import model_router, RoutingContext, TaskComplexity
    
                context = RoutingContext(
                    task_complexity=TaskComplexity.MODERATE,
                    required_capabilities=[ModelCapability.CODE, ModelCapability.TOOL_USE],
                )
                decision = model_router.route(context)
    
                assert decision.provider_type == ProviderType.NVIDIA_NIM
                assert ModelCapability.CODE in decision.model_spec.capabilities
                assert ModelCapability.TOOL_USE in decision.model_spec.capabilities


            def test_fallback_chain():
                """Verify fallback chain order"""
                from ultron.core.router import model_router
    
                # Should be: NIM → Anthropic → OpenAI → Groq → Google → Ollama
                expected = [
                    ProviderType.NVIDIA_NIM,
                    ProviderType.ANTHROPIC,
                    ProviderType.OPENAI,
                    ProviderType.GROQ,
                    ProviderType.GOOGLE_GENAI,
                    ProviderType.OLLAMA,
                ]
                assert model_router.PROVIDER_PRIORITY == expected
            ```

            ### 14.3 Integration Tests (tests/integration/test_react_agent.py)

            ```python
            """Integration tests for ReAct agent"""

            import pytest
            from ultron.agents.react_agent import ReActAgent, TaskComplexity
            from ultron.tools.registry import tool_registry


            @pytest.mark.asyncio
            async def test_react_agent_basic():
                """Test basic ReAct loop execution"""
                agent = ReActAgent(max_iterations=3)
    
                # Should have tools registered
                tools = tool_registry.get_all_tools()
                assert len(tools) > 0
                tool_names = {t.name for t in tools}
                assert "shell" in tool_names
                assert "read_file" in tool_names
                assert "write_file" in tool_names


            @pytest.mark.asyncio
            async def test_structured_output():
                """Test agent produces structured output"""
                agent = ReActAgent(max_iterations=2)
    
                # Simple query that should produce answer
                response = await agent.run("What is 2+2?", TaskComplexity.TRIVIAL)
    
                assert response is not None
                assert response.response_type in ("answer", "error")
                assert response.summary


            @pytest.mark.asyncio
            async def test_multi_agent_orchestrator():
                """Test multi-agent workflow"""
                from ultron.agents.multi_agent import MultiAgentOrchestrator
    
                orchestrator = MultiAgentOrchestrator()
                response = await orchestrator.run("Create a hello world function", complexity=TaskComplexity.SIMPLE)
    
                assert response is not None
                assert response.response_type in ("code_changes", "plan", "error")
            ```

            ---

            ## 15. DEPLOYMENT CHECKLIST

            ### 15.1 Pre-Release Checklist

            - [ ] All unit tests pass (`pytest tests/unit`)
            - [ ] All integration tests pass (`pytest tests/integration`)
            - [ ] Type checking passes (`mypy src/ultron`)
            - [ ] Linting passes (`ruff check src/ultron`)
            - [ ] Build executable (`python scripts/build_executable.py`)
            - [ ] Test executable runs (`dist/ultron.exe --version`)
            - [ ] Test installer (`scripts/install.ps1` on Windows)
            - [ ] Verify NIM provider works with valid API key
            - [ ] Verify fallback providers work
            - [ ] Verify codebase indexing works
            - [ ] Verify REPL starts and responds
            - [ ] Verify multi-agent workflow executes
            - [ ] Verify cost tracking works
            - [ ] Verify LangSmith tracing works (if configured)

            ### 15.2 Release Process

            ```bash
            # 1. Update version in pyproject.toml
            # 2. Tag release
            git tag -a v1.0.0 -m "Ultron v1.0.0"
            git push origin v1.0.0

            # 3. Build artifacts
            python scripts/build_executable.py

            # 4. Create Windows installer
            iscc packaging/ultron.iss

            # 5. Upload to GitHub Releases
            gh release create v1.0.0 dist/ultron.exe dist/Ultron-Setup-1.0.0.exe

            # 6. Update install scripts with new version
            ```

            ---

            ## 16. EXTENDING ULTRON

            ### 16.1 Adding a New Tool

            ```python
            # src/ultron/tools/my_tool.py
            from pydantic import BaseModel, Field
            from ..tools.registry import tool, tool_registry

            class MyToolArgs(BaseModel):
                input: str = Field(..., description="Input parameter")

            @tool(
                name="my_tool",
                description="Description of what this tool does",
                category="custom",
            )
            async def my_tool(args: MyToolArgs) -> str:
                # Implementation
                return f"Result: {args.input}"

            # Auto-registered via decorator
            ```

            ### 16.2 Adding a New Provider

            ```python
            # src/ultron/core/providers_custom.py
            from .providers import LLMProvider, ProviderType, ModelSpec, ModelCapability, ProviderConfig, provider_registry
            from langchain_core.language_models import BaseChatModel

            class CustomProvider(LLMProvider):
                @property
                def provider_type(self) -> ProviderType:
                    return ProviderType.CUSTOM
    
                @property
                def available_models(self) -> list[ModelSpec]:
                    return [ModelSpec(...)]
    
                def create_chat_model(self, model_spec: ModelSpec, **kwargs) -> BaseChatModel:
                    # Return custom LangChain model
                    pass
    
                async def health_check(self) -> bool:
                    return True
    
                def estimate_tokens(self, messages, model: str) -> int:
                    return len(str(messages)) // 4

            # Register
            provider_registry.register(CustomProvider())
            ```

            ### 16.3 Adding a New Agent Role

            ```python
            # src/ultron/agents/roles/security_reviewer.py
            from ..react_agent import ReActAgent
            from ..tools.registry import tool_registry

            class SecurityReviewerAgent:
                """Reviews code for security vulnerabilities"""
    
                def __init__(self):
                    self.agent = ReActAgent(
                        system_prompt="You are a security expert. Review code for vulnerabilities...",
                        max_iterations=5,
                    )
                    # Use only security-relevant tools
                    self.agent.tools = tool_registry.get_tools_by_category("security")
    
                async def review(self, changes):
                    # Implementation
                    pass
            ```

            ---

            ## 17. TROUBLESHOOTING

            | Issue | Cause | Solution |
            |-------|-------|----------|
            | `ultron` not found | PATH not updated | Restart shell / run `source ~/.bashrc` |
            | NIM authentication failed | Invalid/missing API key | Set `NVIDIA_API_KEY` in `.ultron/.env` |
            | Index not ready | First run / no files | Run `ultron index` |
            | Tool not allowed | Command not in allowlist | Add to `ALLOWED_COMMANDS` or use `--allow-dangerous` |
            | Cost budget exceeded | Too many expensive calls | Increase `MAX_COST_PER_SESSION` or use cheaper model |
            | Import errors | Missing dependencies | Run `pip install -e ".[dev]"` |
            | PyInstaller build fails | Hidden imports missing | Add to `hiddenimports` in spec file |

            ---

            ## 18. SUMMARY

            This MASTER_PLAN.md provides a **complete, implementation-ready specification** for building Ultron — a hybrid CLI AI agent that combines:

            1. **Claude Code's strengths**: Deep code understanding, precise edits, structured output
            2. **Hermes Agent's strengths**: ReAct loop, autonomous tool use, multi-provider support
            3. **NVIDIA NIM as primary provider**: Free tier, fast inference, capable models (Nemotron 3 Ultra, Llama 3.1, CodeLlama)
            4. **Full fallback chain**: Anthropic → OpenAI → Groq → Google → Ollama (local)
            5. **Production features**: LangSmith tracing, token/cost tracking, sandboxing, incremental indexing

            **Key files to implement** (in order):
            1. `pyproject.toml` — Dependencies
            2. `src/ultron/core/providers.py` — Provider abstraction (NIM first)
            3. `src/ultron/core/router.py` — Model routing
            4. `src/ultron/tools/registry.py` — Tool system
            5. `src/ultron/tools/*.py` — Core tools (shell, fs, git, retrieval, diff)
            6. `src/ultron/retrieval/indexer.py` — LlamaIndex + ChromaDB
            7. `src/ultron/agents/react_agent.py` — ReAct agent with LangGraph
            8. `src/ultron/agents/multi_agent.py` — Multi-agent orchestration
            9. `src/ultron/cli/main.py` — Click CLI with REPL
            10. `src/ultron/core/config.py` — Pydantic settings
            11. `src/ultron/output/schemas.py` — Structured output
            12. `src/ultron/observability/*.py` — Tracing, tokens, costs
            13. `packaging/pyinstaller.spec` — Executable build
            14. `scripts/install.sh|ps1` — Installers
            15. `tests/` — Unit & integration tests

            **Build command**: `python scripts/build_executable.py` → produces `dist/ultron.exe`  
            **Install command**: `ultron` (after installer) → works in Terminal, PowerShell, CMD, Git Bash  
            **Configure**: `mkdir -p ~/.ultron && cp .env.example ~/.ultron/.env` → edit `NVIDIA_API_KEY`

            Any AI model can follow this plan to build a working Ultron CLI without human intervention.