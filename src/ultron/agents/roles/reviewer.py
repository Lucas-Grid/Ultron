"""
Reviewer Agent — Reviews code changes for quality and correctness.
Uses model routing to select the best model for code review.
"""

from typing import List
from pydantic import BaseModel, Field

from ..react_agent import ReActAgent
from ...tools.registry import tool_registry
from ...tools import *  # noqa: F401, F403
from ...core.router import model_router, RoutingContext, TaskComplexity
from ...core.providers import ModelCapability
from ...output.schemas import CodeChange


class ReviewResult(BaseModel):
    """Structured review output"""
    feedback: List[str] = Field(default_factory=list)
    approval: str = "approved"  # approved | needs_changes | rejected
    summary: str = ""


class ReviewerAgent:
    """Reviews code changes using the best available model for analysis."""

    def __init__(self):
        self.reviewer_prompt = """You are a Senior Code Reviewer. Review code changes for quality, correctness, and security.

Check for:
1. Security vulnerabilities (injection, path traversal, etc.)
2. Logic errors and edge cases
3. Code style and consistency with existing codebase
4. Missing error handling
5. Test coverage

Use read_file to inspect changed files. Use shell to run linting if available.

OUTPUT FORMAT:
After reviewing, provide your assessment in the FINAL ANSWER JSON:
{{
  "response_type": "answer",
  "summary": "Brief review summary",
  "changes": [],
  "commands_run": [],
  "tests_run": [],
  "next_steps": ["List any critical issues found", "Or confirm approval"]
}}

Mark critical issues by prefixing with "Critical:". Minor issues prefix with "Style:" or "Suggestion:".

AVAILABLE TOOLS: {tool_descriptions}
Maximum {max_iterations} iterations — be thorough but efficient."""

    async def review(self, changes: List[CodeChange]) -> ReviewResult:
        """Review code changes using the best model for analysis."""
        routing_ctx = RoutingContext(
            task_complexity=TaskComplexity.MODERATE,
            required_capabilities=[ModelCapability.CODE, ModelCapability.REASONING],
            estimated_tokens=2000,
        )
        decision = model_router.route(routing_ctx)

        agent = ReActAgent(
            system_prompt=self.reviewer_prompt,
            max_iterations=4,
            forced_model=decision.model_spec,
        )

        changes_desc = "No changes to review" if not changes else "\n".join(
            f"- {c.file_path}: {c.description}\n  Diff:\n{c.diff[:500]}"
            for c in changes
        )

        result = await agent.run(
            f"Review these code changes:\n{changes_desc}",
            TaskComplexity.MODERATE,
        )

        feedback = []
        if hasattr(result, 'next_steps') and result.next_steps:
            feedback = result.next_steps
        if result.response_type.value == "error":
            feedback = ["Critical: Review failed - " + result.summary]

        has_critical = any("critical" in f.lower() for f in feedback)
        approval = "needs_changes" if has_critical else "approved"

        return ReviewResult(
            feedback=feedback,
            approval=approval,
            summary=result.summary,
        )
