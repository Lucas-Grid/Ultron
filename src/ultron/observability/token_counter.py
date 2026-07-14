"""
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
                self._encoders[model] = tiktoken.encoding_for_model(model)
            except KeyError:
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