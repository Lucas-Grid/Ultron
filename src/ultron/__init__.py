"""Ultron — Hybrid CLI AI Agent (Claude Code + Hermes Agent)"""

# Suppress noisy warnings before any imports
import warnings
warnings.filterwarnings("ignore", message="Field \"model_id\" has conflict.*")
warnings.filterwarnings("ignore", message="Found.*in available_models.*unknown type")
warnings.filterwarnings("ignore", category=DeprecationWarning, module="langchain")

__version__ = "0.1.0"
