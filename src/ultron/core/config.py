"""
Configuration Management — Pydantic Settings with env file support
"""

import os
from pathlib import Path
from typing import Optional, List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from dotenv import load_dotenv


def _find_env_file() -> str:
    """Search for .ultron/.env or .env in CWD and parent directories."""
    cwd = Path.cwd()
    for d in [cwd] + list(cwd.parents):
        for candidate in [d / ".ultron" / ".env", d / ".env"]:
            if candidate.exists():
                return str(candidate)
    return ".env"  # fallback


# Load env file BEFORE anything else
_env_path = _find_env_file()
load_dotenv(_env_path)


class Settings(BaseSettings):
    """Ultron configuration with environment variable support"""
    
    model_config = SettingsConfigDict(
        env_file=_env_path,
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
# Don't initialize at import time — wait for load_config to find .env
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or lazily initialize settings"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


# Backward compatibility: allow `from config import settings`
class _SettingsProxy:
    """Lazy proxy that initializes settings on first attribute access"""
    def __getattr__(self, name):
        return getattr(get_settings(), name)

settings = _SettingsProxy()


def load_config(workspace_root: str) -> Settings:
    """Load config from workspace .env file.
    
    Searches for .env in:
    1. <workspace_root>/.ultron/.env
    2. <workspace_root>/.env
    3. ~/.ultron/.env
    4. ./.env (CWD)
    
    Loads env vars into os.environ so providers that use os.getenv() can find them.
    """
    global _settings
    
    from dotenv import load_dotenv
    
    workspace = Path(workspace_root)
    search_paths = [
        workspace / ".ultron" / ".env",
        workspace / ".env",
        Path.home() / ".ultron" / ".env",
        Path.cwd() / ".env",
    ]
    
    for env_path in search_paths:
        if env_path.exists():
            load_dotenv(str(env_path), override=True)
            break
    
    _settings = Settings()
    _settings.workspace_root = str(workspace_root)
    return _settings
    return settings