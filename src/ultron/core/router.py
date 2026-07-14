"""
Model Router — Intelligent Selection Based on Task Complexity, Cost, Capabilities
NIM-first strategy with fallback chain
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
    Falls back through: NIM → Anthropic → OpenAI → Groq → Google → Ollama (local)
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
        
        # 3. If prefer_local, prioritize Ollama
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
    
    def _estimate_turn_cost(self, model: ModelSpec, prompt_tokens: int) -> float:
        """Estimate cost for a single turn"""
        if prompt_tokens == 0:
            prompt_tokens = 1000  # Default assumption
        completion_tokens = prompt_tokens // 4  # Assume 1:4 ratio
        
        input_cost = (prompt_tokens / 1000) * model.cost_per_1k_input
        output_cost = (completion_tokens / 1000) * model.cost_per_1k_output
        return input_cost + output_cost


# Global router instance
model_router = ModelRouter()