"""
Coder Agent — Implements code changes based on a plan.
Uses model routing to select the best model for code generation.
"""

from typing import List
from pydantic import BaseModel, Field

from ..react_agent import ReActAgent
from ...tools.registry import tool_registry
from ...tools import *  # noqa: F401, F403
from ...core.router import model_router, RoutingContext, TaskComplexity
from ...core.providers import ModelCapability
from ...output.schemas import CodeChange


class CoderResult(BaseModel):
    """Structured coding output"""
    changes: List[CodeChange] = Field(default_factory=list)
    summary: str = ""
    commands_run: List[str] = Field(default_factory=list)


class CoderAgent:
    """Implements code changes using the best available model for coding."""

    def __init__(self):
        self.coder_prompt = """You are a Senior Software Engineer. Implement code changes based on the provided plan.

Execute the plan step by step:
1. Use read_file and list_dir to understand the existing code
2. Use write_file to create new files or edit_file to modify existing ones
3. Use shell to run tests and verify changes
4. Use git to check status

Be precise — make minimal, targeted changes. Don't refactor unrelated code.

AVAILABLE TOOLS: {tool_descriptions}
Maximum {max_iterations} iterations — complete the implementation."""

    async def implement(self, plan: str, existing_changes: List[CodeChange]) -> CoderResult:
        """Implement code changes using the best model for coding tasks."""
        routing_ctx = RoutingContext(
            task_complexity=TaskComplexity.COMPLEX,
            required_capabilities=[ModelCapability.CODE, ModelCapability.TOOL_USE],
            estimated_tokens=4000,
        )
        decision = model_router.route(routing_ctx)

        agent = ReActAgent(
            system_prompt=self.coder_prompt,
            max_iterations=8,
            forced_model=decision.model_spec,
        )

        existing_summary = ""
        if existing_changes:
            existing_summary = f"\n\nEXISTING CHANGES:\n" + "\n".join(
                f"- {c.file_path}: {c.description}" for c in existing_changes
            )

        result = await agent.run(
            f"Implement this plan:\n{plan}{existing_summary}",
            TaskComplexity.COMPLEX,
        )

        return CoderResult(
            changes=result.changes if hasattr(result, 'changes') else [],
            summary=result.summary,
            commands_run=result.commands_run if hasattr(result, 'commands_run') else [],
        )
