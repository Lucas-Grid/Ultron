"""
Documenter Agent — Creates documentation for code changes.
Uses model routing to select the best model for documentation.
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field

from ..react_agent import ReActAgent
from ...tools.registry import tool_registry
from ...tools import *  # noqa: F401, F403
from ...core.router import model_router, RoutingContext, TaskComplexity
from ...core.providers import ModelCapability
from ...output.schemas import CodeChange


class DocResult(BaseModel):
    """Structured documentation output"""
    documentation: str = ""
    changelog_entry: str = ""
    readme_updates: str = ""


class DocumenterAgent:
    """Creates documentation using the best available model for writing."""

    def __init__(self):
        self.doc_prompt = """You are a Senior Technical Writer. Create clear, concise documentation for code changes.

Your job:
1. Read the changed files using read_file
2. Generate appropriate documentation: README updates, docstrings, CHANGELOG entries
3. Match the project's existing documentation style

Create: README updates, docstrings, CHANGELOG entries, API docs.
Keep documentation concise and actionable.

AVAILABLE TOOLS: {tool_descriptions}
Maximum {max_iterations} iterations — produce documentation efficiently."""

    async def document(self, changes: List[CodeChange], test_results: Dict[str, Any]) -> DocResult:
        """Generate documentation using the best model for writing tasks."""
        routing_ctx = RoutingContext(
            task_complexity=TaskComplexity.SIMPLE,
            required_capabilities=[ModelCapability.CODE, ModelCapability.FAST],
            estimated_tokens=1500,
        )
        decision = model_router.route(routing_ctx)

        agent = ReActAgent(
            system_prompt=self.doc_prompt,
            max_iterations=3,
            forced_model=decision.model_spec,
        )

        changes_desc = "No changes to document" if not changes else "\n".join(
            f"- {c.file_path}: {c.description}" for c in changes
        )
        test_summary = f"Tests: {test_results.get('passed', 0)} passed, {test_results.get('failed', 0)} failed" if test_results else "No tests run"

        result = await agent.run(
            f"Document these code changes:\n{changes_desc}\n\n{test_summary}",
            TaskComplexity.SIMPLE,
        )

        return DocResult(
            documentation=result.summary,
            changelog_entry="",
            readme_updates="",
        )
