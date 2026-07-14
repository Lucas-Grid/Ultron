"""
Planner Agent — Creates detailed implementation plans.
Uses model routing to select the best model for planning tasks.
"""

from typing import Optional
from pydantic import BaseModel, Field

from ..react_agent import ReActAgent
from ...tools.registry import tool_registry
from ...tools import *  # noqa: F401, F403 — trigger registration
from ...core.router import model_router, RoutingContext, TaskComplexity
from ...core.providers import provider_registry


class PlanResult(BaseModel):
    """Structured plan output"""
    plan: str = Field(description="Detailed step-by-step plan")
    steps: list = Field(default_factory=list, description="Individual steps")
    estimated_turns: int = Field(default=5)
    required_tools: list = Field(default_factory=list)
    risk_level: str = Field(default="low")


class PlannerAgent:
    """Creates detailed implementation plans using the best available model."""

    def __init__(self):
        self.planner_prompt = """You are a Senior Software Architect. Create detailed, actionable implementation plans.

Given a user request, produce a structured plan that breaks down the work into clear steps.
Consider: architecture, file structure, dependencies, testing strategy, and risk factors.

Use the codebase_retriever tool to understand the existing codebase before planning.
Use list_dir and read_file to inspect the project structure.

OUTPUT FORMAT (JSON):
{{
  "plan": "Detailed step-by-step plan...",
  "steps": [
    {{"step": 1, "description": "Analyze existing codebase", "tool": "codebase_retriever", "expected": "Understand current structure"}},
    {{"step": 2, "description": "Implement feature X", "tool": "write_file", "expected": "New module created"}},
    {{"step": 3, "description": "Run tests", "tool": "shell", "expected": "All tests pass"}}
  ],
  "estimated_turns": 5,
  "required_tools": ["codebase_retriever", "write_file", "shell"],
  "risk_level": "low"
}}

AVAILABLE TOOLS: {tool_descriptions}
Maximum {max_iterations} iterations — be efficient."""

    async def plan(self, query: str, complexity: TaskComplexity) -> PlanResult:
        """Generate an implementation plan using the best model for planning."""
        # Route to the best model for planning (reasoning-heavy task)
        routing_ctx = RoutingContext(
            task_complexity=TaskComplexity.COMPLEX,
            required_capabilities=["reasoning"],
            estimated_tokens=2000,
        )
        decision = model_router.route(routing_ctx)

        agent = ReActAgent(
            system_prompt=self.planner_prompt,
            max_iterations=5,
        )
        # Override the routed model (don't let ReActAgent re-route)
        agent._forced_model = decision.model_spec

        result = await agent.run(
            f"Create a detailed implementation plan for: {query}",
            TaskComplexity.COMPLEX,
        )

        # Extract plan from the response
        return PlanResult(
            plan=result.summary if result.response_type.value != "error" else f"Plan for: {query}",
            steps=[],
            estimated_turns=5,
            required_tools=[],
            risk_level="low",
        )
