"""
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