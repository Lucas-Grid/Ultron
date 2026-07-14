"""
Tester Agent — Runs tests and validates code changes.
Uses model routing to select the best model for test execution.
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field

from ..react_agent import ReActAgent
from ...tools.registry import tool_registry
from ...tools import *  # noqa: F401, F403
from ...core.router import model_router, RoutingContext, TaskComplexity
from ...core.providers import ModelCapability
from ...output.schemas import CodeChange


class TestResult(BaseModel):
    """Structured test output"""
    results: Dict[str, Any] = Field(default_factory=dict)
    coverage: str = "unknown"
    recommendations: List[str] = Field(default_factory=list)


class TesterAgent:
    """Runs tests using the best available model for test execution."""

    def __init__(self):
        self.tester_prompt = """You are a Senior QA Engineer. Run tests and validate code changes.

Your job:
1. Use shell to run the project's test suite (e.g., pytest, npm test)
2. If tests fail, read the error output and suggest fixes
3. Check test coverage if tools are available
4. Recommend additional edge case tests

Use shell to run tests. Use read_file to inspect failing test files.

AVAILABLE TOOLS: {tool_descriptions}
Maximum {max_iterations} iterations — run tests and report results."""

    async def test(self, changes: List[CodeChange]) -> TestResult:
        """Run tests using the best model for test execution."""
        routing_ctx = RoutingContext(
            task_complexity=TaskComplexity.SIMPLE,
            required_capabilities=[ModelCapability.CODE, ModelCapability.TOOL_USE, ModelCapability.FAST],
            estimated_tokens=1500,
        )
        decision = model_router.route(routing_ctx)

        agent = ReActAgent(
            system_prompt=self.tester_prompt,
            max_iterations=5,
            forced_model=decision.model_spec,
        )

        changes_desc = "No changes to test" if not changes else "\n".join(
            f"- {c.file_path}: {c.description}" for c in changes
        )

        result = await agent.run(
            f"Run tests for these code changes:\n{changes_desc}\n\nRun the test suite and report results.",
            TaskComplexity.SIMPLE,
        )

        # Parse test results from the agent response
        results = {
            "passed": 0,
            "failed": 0,
            "commands": result.commands_run if hasattr(result, 'commands_run') else [],
            "summary": result.summary,
        }
        recommendations = result.next_steps if hasattr(result, 'next_steps') else []

        return TestResult(
            results=results,
            coverage="unknown",
            recommendations=recommendations,
        )
